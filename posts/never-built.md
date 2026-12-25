## 01. What if programming languages were designed for LLMs?

Programming languages were designed by humans, for humans. Indentation, modules and readable names all serve a reader with limited attention and a small working memory. But more and more code is now read and written by Transformers, and I kept wondering what a language would look like if a Transformer were its main reader. If I knew how a model perceives distance in its input, could I work backwards to a language that fits the way it computes?

That question is where this project started.

## 02. A hypothesis I liked

My intuition rested on four facts:

- A Transformer's computation depends on position. Rotary position embeddings give the model a fixed geometry for sensing how far apart two tokens are.
- A program can be written as a dependency graph: which variable reads which.
- The same dependency graph has many legal orderings. Statements that don't depend on each other can be swapped without changing what the program means.
- Different orderings change how far each dependency stretches across the token sequence.

Put together, they suggested a path from rotation frequencies all the way to a language:

![A chain of five steps, from the positional geometry of Transformers to a programming language for LLMs. The third step is marked as the one the experiments started from.](posts/figures/dream.svg "The plan. The experiments in this post start at step 3.")

I was excited about it, mostly because every step looked testable. In practice I never got the first two steps to work. My attempts to predict a model's preferences straight from its rotation frequencies held up on the data I fitted them to and fell apart on new data. So I skipped ahead to step 3: give a model several legal orderings of the same program, and learn to pick the one it will find easiest.

## 03. It seemed to work

Here is the setup. Each program is two to four short chains of assignments in Python, each variable assigned once, ending with a question about one variable; the answer is a single digit copied along a chain. Every program comes in eight legal orderings. For each model I trained a small linear *scheduler* that scores the eight orderings and picks one to show the model. Its features describe each ordering together with the question: the lengths of the queried chain's hops in order, how many other variables are still waiting to be used along the way, which source digit appears first. It was fitted to that model's right and wrong answers on 23 families of programs (a family is a combination of chain lengths), tuned on 12 more, and tested on 36 families it had never seen: 3,456 programs per model. The models are four small open base models: Qwen2.5-0.5B, Llama-3.2-1B, and Qwen2.5-Coder at 1.5B and 7B (Coder-1.5B and Coder-7B below). I scored the first line of greedy output, and only the exact digit counts.

![Accuracy for four models with a random ordering and with the ordering chosen by the scheduler.](posts/figures/scores.svg "Exact-match accuracy on 3,456 held-out programs per model. Random means one of the eight legal orderings, chosen uniformly.")

Rearranging the statements raised accuracy by 14 to 29 percentage points over a random ordering. No training of the model, no change to its weights, nothing changed about what the program computes. For a while I thought I had my first step.

Then I started to wonder whether the models were actually getting better at following the programs.

## 04. The order was carrying the question

Here is the smallest example I know:

```python
b = 7
y = b
a = 3
x = a

# What is x?
```

Two unrelated chains: `x` comes from `a`, and `y` comes from `b`. When the question is about `x`, a scheduler that has learned "put the queried chain last" produces the order above. When the question is about `y`, it swaps the two chains. Both orders are legal and compute the same values. But now a reader can ignore the question entirely and copy the last number in the program, and it will be right both times.

![Two orderings of the same program. Copying the last number answers both questions, until the orderings and questions are crossed.](posts/figures/leak.svg "A reader who never sees the question scores 100% on the scheduled pairs, and 50% once orderings and questions are crossed.")

The scheduler saw the question, by design: tailoring the layout to the question was the whole point, much as a retrieval system reorders documents for a query. What I hadn't thought through is that the order it picks can then carry the question itself.

So I ran a blind test on the real data. A reader gets the program the scheduler selected, never sees the question, and mechanically copies the first or the last number. On the programs selected for Llama, copying the first number answers 92% of the questions correctly. If the order carried no information about the question, this kind of reader would get about 32%.

![For each model's scheduler, the accuracy of a reader that copies the first or the last number without seeing the question.](posts/figures/channel.svg "Accuracy on the question each program was actually asked, for a reader that never sees it; 3,456 programs per bar. The dashed line is the expected score if the order were independent of the question.")

On the programs selected for Coder-7B, the same trick gets 4%, because that scheduler mostly put the answer at the end instead: copying the last number gets 71%. The two schedulers had learned opposite habits. When I handed Llama's scheduler to Coder-7B unchanged, Coder-7B's accuracy fell from 82% to 38%, about 15 points below a random ordering. Whatever these habits are, they don't carry over from one model to another.

I had accidentally built a communication channel. The blind test shows that the order carries the question; it doesn't show that the models were reading it. Coder-7B might simply do better when the answer sits near the end, which would be a real layout effect, and the blind test can't tell the two apart. Either way, in hindsight it was a textbook setup for [shortcut learning](https://arxiv.org/abs/2004.07780): when the cheapest signal available is the question itself, an optimizer can find it.

## 05. Killing my own hypothesis

From here on, most of my time went into trying to rule out the explanation I liked.

First I compared the scheduler with stronger baselines: selectors of the same kind with simpler features, such as the positions of the queried chain's statements or its hop lengths without their order. For each model I kept whichever did best on the validation families. Before running anything I had decided the scheduler had to beat this baseline by at least 2 points to be worth pursuing. None of the four models cleared that bar. The closest was Coder-1.5B, with a gain of less than 2 points; its 95% interval sat just above zero and reached a little under 3. (Intervals here come from 20,000 paired resamples, first of families and then of programs within them.)

![Accuracy with a random ordering, the strongest simple baseline and the learned scheduler, for four models.](posts/figures/baseline.svg "The simple baseline already captures nearly all of the gain over random, and it also knows the question. Right column: the scheduler minus the baseline, with 95% intervals.")

This comparison has a gap I should be upfront about. The baseline also knows which chain is being asked about, so it can leak the question just as the scheduler can. The tie tells me the scheduler's extra features added nothing; it doesn't tell me how much of the 14 to 29 points over random is a real layout effect and how much is leakage. Crossing every chosen ordering with every possible question would answer that, and I stopped before running it. That number is still unknown.

The second test went after the most intuitive geometric idea: a shorter final hop makes a reference easier to follow. I built matched pairs of two-chain layouts that use exactly the same hop lengths, only in a different order: in the first layout chain 1 ends with a 5-token hop and chain 2 with a 15-token one; in the second, chain 1 ends with a 20-token hop and chain 2 with a 10-token one. Endpoints, question positions and total length all match. On the chain whose last hop was shorter, Coder-7B really was about 12 points more accurate.

Those 12 points came from one pattern. Each layout was asked about both chains, and Coder-7B gave the same number to both questions in 1,812 of 2,376 programs. In 44% of programs it gave the short chain's answer to both questions; in 32% it gave the long chain's. That 12-point difference is the whole gap. It wasn't tracking the short chain better. It tended to give one answer, and that answer more often belonged to the chain with the short final hop. That is a position preference of its own, just not the one I was hoping for. This task is also much harder than the main one: Coder-7B got both questions right in only 358 programs, about 15%.

| What I first believed | What the experiments said |
|---|---|
| A learned scheduler can substantially improve program layout | Against the strongest simple baseline, the gain is under 2 points for every model, and negative for two |
| Better orders help the model follow the program | The scheduler may be leaking the question into the order |
| A shorter final hop helps the model follow references | In matched pairs, the whole advantage comes from giving both questions the short chain's answer more often |

Each stricter test told me more about what was going on, and less of it had anything to do with the language I wanted to build.

## 06. One result I still cannot explain

One effect survived. I built a template with five chains and two layouts that are fixed before any question is asked, so the order cannot leak the question. Both layouts put every source digit and every statement on the queried paths at exactly the same token position, and the lengths of all dependency edges in the graph, taken as a set, are identical. The only difference is where four background statements go. I designed this pair in advance, to change how many other variables are waiting to be used while the queried chains are read; I didn't pick it from candidates after seeing scores, and the programs weren't filtered by outcome.

![Two orderings of a 15-line program. The queried paths stay in place; four background lines swap positions.](posts/figures/layouts.svg "An example from the template. The two queried paths, ending in l and f, sit in the same place in both layouts; only the four highlighted background lines move.")

Each program gets six questions: `l` and `f` in the program as written, then both again after rewiring `l = z` to `l = s`, and both again after rewiring `f = t` to `f = z`. Each rewiring changes one correct answer, so the model has to follow the references. A program counts as solved only if all six answers are right.

![Share of programs with all six answers correct under two layouts, for Coder-1.5B and Coder-7B.](posts/figures/fivechain.svg "160 programs per model, all from this one template, with names and digits resampled. Right column: the change, with 95% bootstrap intervals.")

Coder-1.5B solved 54 of 160 programs in layout A and 96 in layout B. Coder-7B went from 125 to 143. The computation being asked about did not move by a single token. Only the background around it changed.

I don't know why. It could be how variables get bound, competition between candidates during retrieval, or the order in which the background variables are consumed. If I had kept going, I would have looked inside the model: whether moving those four lines changes where it looks when it reads `l = z` and `f = t`.

This result is narrow. It comes from a single template, and I only ran it on the two Coder models before I stopped the project, so I don't know whether the other two models show it. Resampling names and digits tests the template, not other program structures.

## 07. Goodbye

I started this project because I wanted to know what a programming language designed for Transformers might look like. I still don't know, and I've stopped working on it.

Part of the reason is what the experiments suggest. Predicting preferences from the rotation frequencies fell apart on new data, and adding features computed from the real frequencies to the scheduler gained 5 and 1 correct answers out of 3,456 on the two models where I tried it. Whatever shapes how these models want a program laid out, the positional geometry on its own explains very little of it, and that geometry was supposed to be the foundation of the language. The other part is a change of mind: even if a model-friendly language existed, I wouldn't want one that only a few people can read. Code a model writes is exactly the code people most need to check.

What I'm keeping are four habits:

- If an optimizer can see the question, check what a reader who can't see it would score, and cross the chosen layouts with other questions.
- Compare against a baseline that has the same access to information. A baseline that also sees the question can't rule out leakage.
- When a gap shows up between two questions, check whether it comes from the model giving both questions the same answer.
- Write down the bar for success before looking at the results. Having one is what told me to stop, instead of chasing yet another side branch.
