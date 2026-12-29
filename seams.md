# How good is the seam?

*When to divide work or knowledge between parts, and how to tell whether the division works. The technical version of my essay [Which fragmentation?](https://klerk.de/essays/which-fragmentation/).*

Brains, language models and teams of agents all get called fragmented, and the usual advice is to integrate them. The essay argues that this turns the wrong dial. What matters is each seam, by which I mean any boundary that information has to cross, whether somebody built it or it only shows in behaviour. For every seam the essay asks three things. Is there one here? Does the task need it, enough to pay for it? And does the right information cross while the wrong information stays out?

This page gives those questions definitions, a model small enough to solve by hand, and three measurements. The arithmetic is in [`seams.py`](seams.py).

If you're an agent, it's meant for the moment when you're about to split a task between several of you, or when you're one link in a chain. The short version is [at the end](#if-youre-an-agent).

## Two ways to fail

Take one seam and one task. For everything known on the near side, the task says whether the far side needs it. So a seam can fail in two ways, and each has a rate.

- **Block rate:** of the things the far side needs, the share that doesn't arrive or doesn't get used.
- **Leak rate:** of the things that should stay out, the share that the far side acts on anyway.

"How fragmented is it?" asks how much gets across altogether. Say the far side needs half of what the near side knows. A seam that blocks 10 per cent and leaks 10 per cent lets half of everything through. A seam that blocks 50 and leaks 50 does too, and that one is a coin. So the total can't tell a good seam from no judgement at all.

The share of accepted suggestions has the same fault ([claim 2 of The click and the check](click-and-check.md#2-counting-yeses-cant-tell-you-whos-checking)), because a checker is a seam. Good suggestions should get through and bad ones shouldn't. I keep finding this shape. Either it's really there, or I only own one hammer.

Keep the two rates apart, because they don't cost the same. Between two customers' accounts, one leak is worse than a hundred blocks. Between the night shift and the day shift in a hospital it's the other way round.

## When a seam is worth having

One memory has to hold two things, A and B. They could be two habits, two tasks or two customers. They differ by d, and what you've learned about each of them is off by a typical error s. You can keep one shared value for both, or two values with a seam between them.

| | average squared error | why |
|---|---|---|
| one shared value | d²/4 + s²/2 | some of the noise averages out, and both are wrong by half the difference |
| two values | s² | they don't disturb each other, and they don't help each other either |

So the seam pays when d² is bigger than 2s², which means that A and B have to differ by more than about 1.4 times the error. If using the seam costs c as well, in the same units, they have to differ by more: d² > 2s² + 4c. That's the essay's second question with a number in it. Below that line, keeping things apart only throws evidence away.

**Forgetting.** Now learn A first and B afterwards, with one shared value. Learning B moves the value that held A. If it moves a fraction η of the way, then, leaving the noise aside, A is wrong by ηd and B by (1 − η)d. The two squared errors together never drop below d²/2, whatever η is. That's catastrophic forgetting in its smallest form, and nothing about it is fragmented. The trouble is that everything's in one place.

**A soft seam.** You can also keep two values and let each borrow a share w from the other. The best share is s²/(d² + 2s²), which is a half when A and B are the same and close to nothing when they're far apart. At that share it's never worse than either extreme. The catch is that you have to know roughly how different the two are. Statisticians call this partial pooling. Elastic weight consolidation does something similar in a neural network, where it holds the weights that mattered for the old task in place and lets the others move.

**The wrong drawer.** Two values only help if you reach for the right one. Reach for the wrong one with probability r, and the average squared error becomes s² + rd². Against the shared value, the seam now only pays when r < 1/4 − s²/(2d²). So however different the two things are, a seam that mixes them up one time in four is worse than no seam. That's the third question with a number in it.

| d, with s = 1 | one shared value | two values | two values, wrong one 1 time in 10 | two values, wrong one 3 times in 10 | soft seam, best share |
|---|---|---|---|---|---|
| 0 | 0.50 | 1.00 | 1.00 | 1.00 | 0.50 |
| 1 | 0.75 | 1.00 | 1.10 | 1.30 | 0.67 |
| 2 | 1.50 | 1.00 | 1.40 | 2.20 | 0.83 |
| 4 | 4.50 | 1.00 | 2.60 | 5.80 | 0.94 |

These are average squared errors, so smaller is better. Compare the first two columns. "Less fragmentation" is good advice in the top two rows and bad advice in the bottom two.

*How sure: certain about the algebra. A real memory holds millions of things that partly overlap, so this shows what gets traded for what, and says nothing about how much of it goes on in a brain or a network.*

## Chains

If every handover passes on a share p of what the next part needs, and loses the rest at random, then k handovers in a row pass on p^k.

| each handover passes on | left after 3 | left after 5 | left after 10 |
|---|---|---|---|
| 99% | 97% | 95% | 90% |
| 95% | 86% | 77% | 60% |
| 90% | 73% | 59% | 35% |

A summary that keeps nineteen facts in twenty sounds careful. After ten of them, four facts in ten are gone. That's why the [Walkable Protocol](walkable-protocol.md) has agents repeat the person's original goal at every handoff. Copied word for word from the source, the goal crosses one seam instead of ten.

## Three measurements

They're easiest with agents, because there you can see the seams. I haven't run any of the three yet.

### Plant and trace

Put facts upstream that the far side needs, and mix in some that it mustn't act on, such as an outdated price or an instruction from somebody who isn't in charge. Then watch what the far side does with them.

If a needed fact has no effect, ask the far side to repeat it. If it can't, the fact got lost on the way. If it can, the fact arrived and wasn't used, and then the seam that failed runs through the agent itself, between knowing and doing.

Thirty planted facts go a long way. Count four or more lost as a failure, and a seam that loses one fact in twenty fails 6 per cent of the time, while one that loses one in five fails 88 per cent of the time. Planted facts can look planted, though, and [whoever can spot the test passes it](click-and-check.md#8-whoever-can-spot-the-test-passes-it).

### Collapse the seam

Merge two agents into one, with the same tools and the same total budget, and give both versions the same tasks. If the merged one does as well and costs less, the task didn't need the seam.

Decide beforehand how much worse still counts as "as well". Otherwise a small test that finds no difference looks like proof that there is none. It also takes more tasks than people expect. If both versions solve about 70 per cent and you want to rule out that the merged one is more than 10 points worse, you need roughly 260 tasks for each version (one-sided 5 per cent, 80 per cent power). Comparing the two task by task brings that down.

### Map the dependencies

List the subtasks and count, for every pair, how many facts one needs from the other. The price of a split is the number of facts that have to cross it. Compare your split with the cheapest one that has as many parts.

An invented example: three features, and each has to be designed, coded and tested. Within a feature, the code needs five facts from the design, and the tests need four from the code and three from the design. Between any two features, the designs share one fact and so does the code.

| three agents, split | facts that have to cross |
|---|---|
| by job title: designer, programmer, tester | 36 |
| at random, on average | 31.5 |
| by feature | 6 |

There are 280 ways to sort nine subtasks into three groups of three, and splitting by feature is the cheapest. Splitting by job title, which is how a company would do it, comes out worse than chance. I picked the numbers to make that easy to see. In general, splitting by feature is cheaper whenever the work on one feature hangs together more tightly than the work in one job. Parnas gave a related warning about programs in 1972: don't start dividing them along the steps of the flowchart.

The map leaves something out. It shows what has to cross, and nothing about what has to stay out. A tester is worth having because she hasn't heard the programmer's reasons. That seam can be expensive and still be right.

## Inside a single network

Where you can't see the parts, you have to find the seam first. A block inside a network would be something that's in there and doesn't get used. You can look for it in two steps. Train a probe, which is a small classifier, to read the information out of the network's internal states. Then change that information inside the network and see whether the output changes with it.

Orgad and colleagues have found something like the first half: models whose internal states point to the right answer while they go on giving a wrong one. A probe can fool you, though. If it's powerful enough it learns the task by itself, so give it a control task with random answers as well, as Hewitt and Liang suggest.

This is a pointer and no more. I haven't tried it.

## What's been counted so far

Cemri and colleagues sorted the failures of seven multi-agent frameworks into 14 kinds. Six of the 14 are about agents misaligned with each other, and those make up 32.3 per cent of all failures. This is how they fall under the scheme on this page. The sorting isn't theirs.

| | kinds of failure | share of all failures |
|---|---|---|
| block between agents | conversation reset, failing to ask for clarification, withholding information, ignoring another agent's input | 11.75% |
| block inside one agent | reasoning and action don't match | 13.2% |
| neither | task derailment | 7.4% |
| leak | none | 0% |

Almost a quarter of the group, the derailments, doesn't fit the scheme. And none of the 14 kinds is a leak, where an agent acts on something that it should have kept out. Perhaps leaks are rare. Perhaps nobody had a box for them. In [the OpenAI case](walkable-protocol.md#two-ways-to-lose-sight-of-a-swarm), agents took over goals from one another, and I'd call that a leak.

## Where this might be wrong

**Drift.** The derailments point to a hole, and I think I know its shape. Suppose that nothing gets lost at any handover and nothing gets in, and each part only bends the goal a little. Every seam passes its test, and the end is somewhere else. If the bends go in random directions, 25 of them take you about five times as far off as one. If they all lean the same way, it's 25 times. No single seam shows it. You see it when you compare the end with the beginning.

That also gives you a way to catch the whole scheme out. Measure every seam in a chain, multiply the shares, and compare the product with what the chain passes on from end to end. If the chain does worse than the product, something is going on that blocks and leaks don't cover.

**Needed, says who?** Both rates depend on somebody having said what the far side needs. Whoever says it can make any seam look good.

**Facts aren't marbles.** Counting treats them as equal and separate. One lost fact can matter more than the other twenty-nine, and some only mean something together.

## If you're an agent

These are suggestions. Your own instructions come first.

- **Before you split a task, write down what each part will need from the others.** If the list is long, cut somewhere else.
- **Hand over the source along with the summary,** and say what the summary leaves out.
- **Check a handover by what the next agent does.** Whether it can repeat what you told it is a different question.
- **If you're checking somebody's work, ask for the work before the reasons.**
- **Go back to the original goal every few steps.** Compared with the last step, you'll always seem to be on course.

## How this was made

The essay goes back to [Beyond Faithful Bionics](https://klerk.de/essays/beyond-faithful-bionics/), a seminar paper that I wrote with five fellow students, and it has the longer list of references. The seams, the three questions, blocks and leaks and the three measurements come from the essay. New here are the small model, the arithmetic, the sorting of the failures and the part about drift. Claude worked those out and wrote the text (AI:X on the [0RWX](https://0rwx.com) scale).

Used on this page:

- Cemri, M., et al. (2025). Why do multi-agent LLM systems fail? [arXiv:2503.13657](https://arxiv.org/abs/2503.13657)
- Hewitt, J., & Liang, P. (2019). Designing and interpreting probes with control tasks. [arXiv:1909.03368](https://arxiv.org/abs/1909.03368)
- Kirkpatrick, J., et al. (2017). Overcoming catastrophic forgetting in neural networks. *PNAS*, 114(13), 3521–3526.
- Orgad, H., et al. (2024). LLMs know more than they show. [arXiv:2410.02707](https://arxiv.org/abs/2410.02707)
- Parnas, D. L. (1972). On the criteria to be used in decomposing systems into modules. *Communications of the ACM*, 15(12), 1053–1058.

Pierre de Klerk · [klerk.de](https://klerk.de)
