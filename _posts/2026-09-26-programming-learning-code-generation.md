---
title: "Who still understands the code?"
description: "Code now costs almost nothing to produce, and understanding it still takes a person real time. The history of that worry, what the experiments say, and two small tools for your own repository."
date: 2026-09-26 12:00:00 +04:00
image:
  path: assets/img/prog-learning/banner.jpg
  alt: "Two women operating ENIAC, U.S. Army photograph, public domain"
categories: [Programming]
tags: [Learning, Code Generation, Software Engineering, AI]
math: true
---

In January 1954 a compiler at MIT could already take algebra and turn it into machine instructions. J. Halcombe Laning and Neal Zierler had it running on the Whirlwind computer, and most programmers paid it little attention. John Backus, who went on to lead the FORTRAN project, later described why. Many programmers of that decade "began to regard themselves as members of a priesthood guarding skills and mysteries" far too complex for ordinary people, and they "regarded with hostility and derision" plans to open programming to more of them [\[1\]](#ref-1).

It is easy to laugh at them now, since the compiler won and nobody misses hand-assigning memory addresses. But they had hold of something real. A person who writes the machine instructions knows what the machine will do, and a person who writes the algebra is trusting a translation. The trade paid off because the translation is exact, so the same formula gives the same instructions and you can reason about your program without ever reading them.

The worry is far older than computers. In Plato's *Phaedrus* a king is offered the invention of writing and turns it down with an argument you have heard about every tool since. It "will create forgetfulness in the learners' souls", he says, because they will trust to external characters and they "will appear to be omniscient and will generally know nothing" [\[2\]](#ref-2). We know he said it because Plato wrote it down.

So the old answer to "this will make people stupid" is that it usually moves the knowing somewhere else, and that is fine as long as what you stop knowing is safe to stop knowing. Code generation puts that condition under strain. A model that writes a function from a sentence is not an exact translator. The same request can give different code, the sentence leaves things out, and the only way to learn what was decided for you is to read the result and understand it.

I met a tiny version of this on this very blog. Two posts never showed up on the site, and the build log said why:

```text
Skipping: _posts/2025-09-2-c-day1.md has a future date
```

I asked an AI assistant and it blamed the filename, because the day in `2025-09-2` has no leading zero. The real cause was inside the file, where the front matter said `date: 2095-09-2`. Jekyll trusts that line over the filename, and a post from the year 2095 does not get published. The other one said `2079`. The assistant never opened the file. It answered from what files usually look like, and the answer was fluent, plausible and connected to nothing in my repository.

Answers like that are now close to free, and so is code. This post is about what people still need to know to stay in charge of the systems that code builds. I will go from one person's head to a team's memory, put a number on how much a team can keep, and end with two tools you can run on your own code this afternoon.

## The picture in your head

Say what these two prints show before you read on.

```python
def reset(board):
    board = [0, 0, 0]

def clear(board):
    board[:] = [0, 0, 0]

b = [1, 2, 3]
reset(b)
print(b)
clear(b)
print(b)
```

<details markdown="1">
<summary>Answer</summary>

```text
[1, 2, 3]
[0, 0, 0]
```

`reset` points its own local name at a new list, so the caller's list does not change. `clear` changes the list that both names point to.

</details>

If you think a variable is a box holding a value, you will get one of these wrong, and you may have passed every exercise so far anyway. *Structure and Interpretation of Computer Programs* drew the difference decades ago. Here are two structures that print exactly the same:

![SICP figure 3.16: z1 formed by (cons x x)](/assets/img/prog-learning/sicp-sharing.gif){: style="background:#fff;padding:12px;border-radius:8px" }
_Figure 1. `z1`, built with `(cons x x)`, where both halves are one list. SICP figure 3.16, from Abelson and Sussman [\[3\]](#ref-3), CC BY-SA 4.0._

![SICP figure 3.17: z2 formed from two separate lists](/assets/img/prog-learning/sicp-copies.gif){: style="background:#fff;padding:12px;border-radius:8px" }
_Figure 2. `z2`, built from two separate lists. Change one half here and the other stays put, which the printed output will never tell you. SICP figure 3.17, from [\[3\]](#ref-3), CC BY-SA 4.0._

Benedict du Boulay and his colleagues named the thing in your head the **notional machine**, the simplified computer implied by the language you are using [\[4\]](#ref-4). Every programmer runs one, and beginners often run a broken one. In a study across 12 institutions in 7 countries, 556 students answered all 12 questions about tracing or completing short programs, and 23% of them got 4 or fewer right [\[5\]](#ref-5). The wrong versions are specific enough that one project lists 247 of them for Java, Python, JavaScript and Scratch [\[6\]](#ref-6).

"Knowing the code" hides at least four different things. You may know what happens (`reset(b)` leaves `b` alone). You may know why (assignment rebinds a name, slice assignment changes the object). You may know what would happen if something were different, for instance if `board` came from a default argument and the second call saw the first call's data. And you may know why it was written this way, perhaps because three other modules hold a reference to the same board. A generated explanation can hand you the first two. The last two are where bugs and design decisions live.

Experts see structure that beginners cannot. Jorma Sajaniemi noticed that they read variables by the job each one does:

```python
def summarize(temps):
    n = len(temps)             # fixed value
    total = 0                  # gatherer
    hottest = temps[0]         # most-wanted holder
    prev = None                # follower
    fell = False               # one-way flag
    for i in range(n):         # stepper
        t = temps[i]           # most-recent holder
        total += t
        if t > hottest:
            hottest = t
        if prev is not None and t < prev:
            fell = True
        prev = t
    return total / n, hottest, fell
```

Nine such jobs covered 99% of the variables in 109 novice programs, while textbooks usually name two, the counter and the temporary [\[7\]](#ref-7). Where a beginner sees a name, someone who knows these sees a follower and at once asks what it holds on the first pass through the loop.

This gives me a test I can use on myself. You **control** a piece of code when you can say what it should do, why you believe it does, what that belief assumes, and what would show you are wrong. The quickest way to find out is to change something and predict the consequences before running it. A memorised explanation gets you almost nowhere with that, and a real model gets you a long way.

## Building the picture

A model in your head is built by a loop. You predict, you act, you watch, you notice where you were wrong, and you fix the belief. Every tool removes some part of that loop. A debugger makes watching cheap and leaves the predicting to you. Autocomplete removes typing. A search engine removes the hunt for a pattern. An agent can remove all of it at once, so the useful question about any tool is which parts of the loop stay with you.

Try this one before going on. Three players score in six games each. Who is the most consistent?

```text
Ana:   14 15 15 16 15 15
Bilal:  8 22 15 15 15 15
Chen:  10 12 14 16 18 20
```

All three average 15, and most people's first move, adding up the distances from 15, gives zero for everyone because the pluses cancel the minuses. So you try something else ([`consistency.py`](/assets/code/prog-learning/consistency.py)):

```text
         range  sum dev    MAD     SD
Ana          2        0   0.33   0.58
Bilal       14        0   2.33   4.04
Chen        10        0    3.0   3.42
```

The range says Chen is steadier than Bilal. The mean absolute deviation (MAD) says the opposite, and the standard deviation (SD) sides with the range. To choose you must decide what "consistent" means, whether one wild game is worse than a steady drift. That decision is the concept of spread, and you only reach it by having your own idea fail.

Manu Kapur built lessons on this. Ninth-graders in India who had not met standard deviation spent an hour struggling with problems like this and an hour being taught, and only the order differed. The group that struggled first found no correct method at all, yet later scored 6.33 against 3.84 out of 10 on concepts and 5.37 against 3.11 on new problems, with about the same skill at the procedure [\[8\]](#ref-8). A second study added students who critiqued other people's failed attempts. They did worse than students who produced the failures themselves.

My reading of that last result, which Kapur did not test, is that learning happens at the moment a belief *you committed to* is contradicted. Without a commitment there is nothing to contradict. If so, help should arrive after you have guessed, since help that arrives before the guess removes the error that would have taught you. A tutoring experiment points the same way: letting learners make reasonable mistakes and then guiding them to catch those mistakes gave better understanding and transfer than correcting every step against an expert's path [\[9\]](#ref-9).

The other side is just as solid. A novice can burn hours without ever seeing the structure, which is why worked examples help beginners, and the same examples can hold back someone more experienced [\[10\]](#ref-10). The line I draw is between help that **narrows your search** and help that **does your reasoning**. "Look at how the default argument is created" rules out most wrong ideas and leaves the thinking to you. A finished causal chain skips it.

There is one more trap, and I think it is the one most particular to AI. Researchers gave preschoolers a toy with four hidden functions. When an adult demonstrated one of them as a teacher would, the children found on average 0.72 of the other three, against 1.15 to 1.3 when nobody taught [\[11\]](#ref-11). Being told something narrows what you bother to consider. A confident, specific answer is a very strong version of being told, like the one that sent me to my filename.

## When the right answer stops meaning much

Teachers, interviewers and reviewers judge understanding by its products: a correct answer, a working program, a merged pull request, a clear explanation. Those were good evidence because producing them took the knowledge. Once a machine can produce them, a program can be excellent evidence that the program works and very weak evidence that its author understands it.

Tutoring software lets us put numbers on this, because a common method keeps, for each skill, the probability that a student knows it, and updates it with Bayes' rule after every answer, allowing for lucky guesses and careless slips [\[12\]](#ref-12). Above 0.95 the skill counts as mastered. Here it is in a dozen lines ([`bkt.py`](/assets/code/prog-learning/bkt.py)):

```python
L0, T, G, S = 0.2, 0.15, 0.2, 0.1   # known at start, learn per step, guess, slip

def trace(answers):
    p, out = L0, []
    for correct in answers:
        if correct:
            p = p * (1 - S) / (p * (1 - S) + (1 - p) * G)
        else:
            p = p * S / (p * S + (1 - p) * (1 - G))
        p = p + (1 - p) * T
        out.append(round(p, 3))
    return out
```

The quiet assumption is that the answers come from the student. Now let an unseen assistant supply the right answer with probability $$a$$:

$$
P(\text{right} \mid \text{knows}) = a + (1-a)(1-S), \qquad P(\text{right} \mid \text{doesn't}) = a + (1-a)\,G .
$$

A correct answer is evidence only because the first number is bigger than the second, and both slide toward 1 as $$a$$ grows. In bits, one answer about a skill you were 50/50 on carries:

```text
assistance 0.00   ratio 4.50   0.397 bits
assistance 0.50   ratio 1.58   0.141 bits
assistance 0.90   ratio 1.08   0.023 bits
assistance 1.00   ratio 1.00   0.000 bits
```

Worse, a student with a helper produces exactly the same pattern of answers as a student who is simply a good guesser, so no amount of further answers separates them ([`hidden_assistance.py`](/assets/code/prog-learning/hidden_assistance.py)). I simulated 10,000 students who never learned the skill and got answers from an assistant 80% of the time. The unmodified method declared 93% of them masters after 8 attempts.

The same blindness runs inside your own head. The research group METR randomly allowed or forbade AI on 246 tasks done by 16 experienced developers in large projects they knew well [\[13\]](#ref-13). The developers expected to be 24% faster with AI and afterwards believed they had been 20% faster. The clock said they were 19% slower.

![METR: forecasts and estimates of AI speedup vs the observed result](/assets/img/prog-learning/metr-forecast.png)
_Figure 3. What economists, machine-learning experts and the developers themselves predicted, what the developers believed afterwards, and what was measured. From Becker et al. [\[13\]](#ref-13), CC BY 4.0._

Please do not carry away "AI makes developers slower". In February 2026 METR reported that many developers had held back tasks they did not want to do without AI, and its newer estimates lean towards a speedup with uncertainty wide enough to include none [\[14\]](#ref-14). What I take from the first study is narrower and more useful: the feeling of going fast is one more output that can come loose from the thing it used to track.

The obvious fix is to make people explain the code. One preprint tried it with 78 novices [\[15\]](#ref-15). A third worked by hand, a third with unrestricted AI, and a third with AI that made them explain generated code back before using it. Both AI groups built the thing more often. Then the AI was switched off and everyone had to repair a planted race condition, which 69% of the hand group, 23% of the unrestricted group and 62% of the explaining group managed. It is one unreviewed two-hour study, so hold it loosely. It also contains a warning, since 62% of the explanations the gate rejected just repeated the AI's words or the variable names. An explanation can be produced without understanding too.

What is harder to fake is anything that makes you run your own model forward. Predict the output before running it. Say which lines become wrong if one assumption changes. Find the input that breaks code which almost works. Repair a failure you have never seen.

## The team's memory

In 1985 Peter Naur argued that what a programming team builds is only partly the code. The larger part is a **theory**, held in the programmers' heads, of how the problem and the program fit together [\[16\]](#ref-16). He described a compiler handed to a second group with full documentation. The newcomers proposed extensions that were patches, destroying its "power and simplicity", and about ten years later the original structure had been "made entirely ineffective". The documents travelled and the theory did not.

When a running system is no longer backed by that theory in anyone's head, you have **epistemic debt** [\[17\]](#ref-17). It differs from Ward Cunningham's technical debt, which is about code you shipped knowing it needed rework [\[18\]](#ref-18). Clean, well-tested code can be a mystery to everyone who maintains it. So a tool can plausibly lower the first debt and raise the second on the same afternoon, leaving tidier code that fewer people understand.

Knight Capital shows what a payment looks like. On 1 August 2012 the firm deployed new trading code that reused a flag which had once switched on the old Power Peg function. Power Peg had not been used in years and was still there, callable. Seven of eight servers received the new code. The eighth did not, so orders carrying the reused flag woke Power Peg there, and in about 45 minutes Knight lost more than $460 million [\[19\]](#ref-19). The code on that server knew exactly what the flag meant. The people deploying did not have it in mind.

Where does the theory normally live? Mostly in colleagues. When Microsoft developers were surveyed, 66% called understanding why code was written a serious problem, and many teams had an informal "team historian" [\[20\]](#ref-20). Another study watched 17 developers and found that the questions they most often had to set aside were why code was the way it was and what it was supposed to do, because the one person who knew was unavailable [\[21\]](#ref-21). When researchers rebuilt the histories of 10 bugs by interviewing the people involved, the official records turned out incomplete and often wrong [\[22\]](#ref-22).

That theory is built by reading around, which is visibly what AI changes. In METR's screen recordings, reading and searching took a smaller share of the time when AI was allowed:

![METR: percentage of time per activity with and without AI](/assets/img/prog-learning/metr-time.png)
_Figure 4. Share of working time per activity, without and with AI. From [\[13\]](#ref-13), CC BY 4.0._

Human code was never automatically understood either. It gets copied, inherited from people who left and forgotten by its own authors. What changes is the rate, and the loss of something hand-writing gave you for free: the failed attempts, the constraints you ran into and the options you rejected, all of which you carry around after building a thing yourself.

"Document everything" does not repair this, because a full transcript of every thought an agent had is a second unreadable codebase. Keep the little that lets someone rebuild the decision later, and above all what the code cannot say: the assumption that may stop holding, the option you rejected and why, the constraint from outside, the case that once broke things. A commit message for a bill-splitting fix might read:

```text
Split bills in integer cents; give the remainder to the first diners

Constraint: shares must sum exactly to the total (found by a property
test; the float version lost or added a cent).
Rejected: rounding each share and adjusting the last one, because the
last diner could pay noticeably more than the others.
Assumes: amounts under 10^9 cents, one currency per bill.
Written by: coding agent, reviewed by a human who read the test.
```

### Measure it in your own repository

You can get a rough map of who still holds what. `git blame` records who last wrote every line that exists today and when, so a short script ([`who_knows.py`](/assets/code/prog-learning/who_knows.py)) can ask two things of a project: how much of it was last written by someone who has made no commit in the past year, and how much would still be remembered if knowledge faded with a fixed half-life. I ran it on the source of `requests`, the Python library that a large part of the world uses to talk to web servers:

```text
$ python who_knows.py requests --under src --half-life 104
as of 2026-12-26: 5196 lines in 19 files
written by someone with no commit in the last year: 51%
still remembered, half-life 104 weeks:        26%

 lines  top author  active  file
   989        45%     yes  src/requests/models.py
   924        43%     yes  src/requests/utils.py
   758        41%     yes  src/requests/sessions.py
   634        36%     yes  src/requests/adapters.py
```

About half of its lines were last written by people who have not committed in a year. With a generous half-life of two years the script says a quarter is still remembered, and with a half-life of six months it says a tenth. The same script on the smaller library `itsdangerous` gives 13% written by absent authors.

Read those numbers as a map of where to look. Authorship is a poor proxy for understanding in both directions, since a reviewer can know a file they never wrote and an author can forget their own. A library can also be old and calm because it works. The half-life is my assumption, and the output swings with it, which is exactly why it is worth measuring properly. The question to put to your own project is which important files have one main author who has gone.

## A limit on team knowledge

Manny Lehman studied large systems over many releases and found that each one forces its people to become familiar with it again, at a cost that limits how fast it can grow [\[23\]](#ref-23). Factories show the other half: knowledge gained by building things fades quickly [\[24\]](#ref-24). Put the two together and you can write a very small model.

Each week $$G$$ units of new code arrive. The team can turn at most $$A$$ units of not-yet-understood code into understood code. A fraction $$\delta$$ of what is understood is lost each week as people leave, memory fades and code drifts. Call the understood stock $$K$$ and the backlog $$D$$:

$$
K_{t+1} = (1-\delta)\,K_t + A_t, \qquad D_{t+1} = D_t + G_t - A_t + \delta K_t, \qquad A_t \le A .
$$

With a backlog the team learns at full rate, and $$K$$ stops growing where the gains equal the losses:

$$
K^{*} = \frac{A}{\delta} \approx \frac{A\,h}{\ln 2},
$$

where $$h$$ is the half-life of the team's knowledge. The most a team can hold is its learning rate divided by its forgetting rate, and **the rate of writing code is nowhere in it**. Writing faster brings the day the backlog starts closer and leaves the ceiling where it was. Here it is with invented but plausible numbers, a half-life of 26 weeks unless stated ([`assimilation.py`](/assets/code/prog-learning/assimilation.py)):

```text
case                                  cap A/d  backlog from wk  understood yr1    yr5
writing slower than understanding       37510               32            85%    24%
same team, generation x3                37510                3            30%     8%
x3, less residue (half-life 13 wk)      18755                3            19%     4%
x3, assimilation x2                     75020               14            60%    16%
```

Even the slow-writing team ends up understanding a shrinking share, because this model never deletes code, which is a decent argument for deleting some. Tripling the writing moves the start of the backlog from week 32 to week 3. Only $$A$$ and $$h$$ move the ceiling. If reviewing generated code is slower than writing it yourself, $$A$$ falls, and if code you did not struggle with fades faster, $$h$$ falls.

The model is crude and you should attack it. What a team must know is structure, so lines are a bad unit: a small system full of hidden dependencies can be harder to know than a large one with clean interfaces. Knowledge is also lumpy, and the danger is the one critical part that one person holds. What survives the crudeness is the shape, that a rate of learning against a rate of forgetting sets a limit which faster writing cannot lift.

Fred Brooks said in 1986 why writing was never the hard part. The difficulty is in "the specification, design, and testing of this conceptual construct, not the labor of representing it" [\[25\]](#ref-25). You can watch it in one function:

```python
def split_bill(total, people):
    share = round(total / people, 2)
    return [share] * people
```

It passes the two tests most people would write, 90 split three ways and 50 split two ways. The requirement nobody wrote down is that the shares add up to the bill. A property-testing tool finds the smallest way to break it, one cent split between two people ([`split_bill.py`](/assets/code/prog-learning/split_bill.py), [`test_split_bill.py`](/assets/code/prog-learning/test_split_bill.py)). Someone has to know that the missing sentence exists.

## The rare bad day

If the machine does the routine work, the human's job is to catch what it gets wrong. Lisanne Bainbridge described the trap in that job in 1983, writing about industrial plants. Skills decay when unused, and the operator is called in exactly when the automation meets something it cannot handle, so "by taking away the easy parts of his task, automation can make the difficult parts of the human operator's task more difficult" [\[26\]](#ref-26).

On 1 June 2009 an Air France airliner flying from Rio de Janeiro to Paris lost its airspeed readings over the Atlantic and the autopilot disconnected, handing the aircraft to the crew. The French investigators listed among the causes that the crew did not identify the approach to a stall, a loss of lift they needed to recover from, and did not take the stall warning into account [\[27\]](#ref-27). All 228 people on board died. The causes were several, including the instruments and the cockpit displays, and one accident proves no general rule. It does show what Bainbridge meant by the difficult part arriving all at once.

Experiments give the general picture. Pooling 18 studies, researchers found that more automation improved routine performance and worsened performance when the automation failed, mostly once it crossed from **helping you analyse** to **choosing the action for you** [\[28\]](#ref-28). In code that is roughly the line between an assistant that tells you where to look and one that writes the fix. A review of automation bias, the habit of following an aid into its mistakes, found that training or instructions did not prevent it [\[29\]](#ref-29).

I suspect this gets sharper as models improve, and this is a prediction that could be wrong: reviewers of an assistant that is right 99% of the time will miss more of its planted mistakes than reviewers of one that is right 90% of the time. If so, teams may need to plant mistakes in review on purpose to keep the skill alive.

There is an early sign outside programming. At four endoscopy centres in Poland that began using AI to spot polyps, doctors' detection rate on examinations done **without** it fell from 28.4% to 22.4%, comparing the three months before with the three after [\[30\]](#ref-30). It is observational and short. Navigation shows a slower version:

![Dahmani and Bohbot, figure 1: the virtual navigation tasks](/assets/img/prog-learning/gps-fig1.png)
_Figure 5. The virtual mazes used to test spatial memory without any device. From Dahmani and Bohbot [\[31\]](#ref-31), CC BY 4.0._

People with more lifetime GPS use did worse at these mazes, and among 13 retested three years later, more GPS use in between went with a steeper decline.

![Dahmani and Bohbot, figure 6: longitudinal decline with GPS use](/assets/img/prog-learning/gps-fig6.png)
_Figure 6. Change in spatial memory over three years against GPS use in that time, 13 people. From [\[31\]](#ref-31), CC BY 4.0._

## Safe forgetting

Now the case on the other side, which deserves to be taken seriously. In 1986, when many expected calculators to ruin arithmetic, a review of 79 reports found that calculators used alongside normal teaching improved average students' pencil-and-paper skills, except in grade four [\[32\]](#ref-32). Why did that tool not hollow people out?

My guess is that what matters is the share of chances to practise that you hand over. The calculator children still did sums by hand in class. A driver who follows the arrow on every trip hands over nearly all of it, and so did the endoscopist who let the software do the looking. The second thing that matters is how much else rests on the skill. Forget a piece of CSS syntax and you lose a search. Forget that two names can point at one object and you lose debugging, reasoning about mutation, concurrency and most of API design along with it.

Forgetting is part of thinking well, and we hand memory to paper and machines all day [\[33\]](#ref-33). Edsger Dijkstra put the reason in one line of his 1972 Turing lecture: "The competent programmer is fully aware of the strictly limited size of his own skull" [\[34\]](#ref-34). So the question is what to keep in it. My rule is to keep what comes up often, what you need to diagnose a failure, what transfers to other work, and what many other skills stand on. Everything else can live in the tool. I do not know the full list. Aliasing is on mine, reading assembly I am unsure about, and I suspect my list is partly just what I happened to learn.

## On your next change

Here is what I would do with all this, on an ordinary working day.

**Guess before you ask.** Write one sentence saying what you think is wrong or how you would build it, then ask the model. The sentence takes a minute and turns the answer into a correction, which is where the learning is.

**Ask for a place to look before you ask for the fix.** "Which part of this would you check first, and why?" narrows the search and leaves you the reasoning.

**Break one line and predict.** This drill ([`break_it.py`](/assets/code/prog-learning/break_it.py)) changes one operator in a file of yours, asks which tests will fail, runs them and puts the file back. Try it by hand first. This function cuts a list into pages:

```python
def pages(items, size):
    out, page = [], []
    for item in items:
        page.append(item)
        if len(page) == size:
            out.append(page)
            page = []
    if len(page) > 0:
        out.append(page)
    return out

def test_exact():     assert pages([1, 2, 3, 4], 2) == [[1, 2], [3, 4]]
def test_remainder(): assert pages([1, 2, 3], 2)    == [[1, 2], [3]]
def test_empty():     assert pages([], 2)           == []
```

The last `> 0` becomes `>= 0`. Which tests fail?

<details markdown="1">
<summary>Answer</summary>

`test_exact` and `test_empty` fail, because an empty last page is now appended whenever nothing is left over. `test_remainder` still passes, since it always has something left over. If you guessed that the remainder test would catch a change to the remainder line, your model had the line right and the behaviour backwards.

</details>

When no test fails, you have learned something too: either the change is harmless or a test is missing, and deciding which takes exactly the understanding this post is about.

**Write down what the code cannot say** in the commit, in the four lines shown earlier: the constraint, what you rejected, what you assumed and who checked it.

**Run the map once a quarter** and pick one file that matters and has one absent author. Have someone read it and change something small in it, so that a second head holds the theory.

## Tests that could sink this

Several claims above are mine, and each can be tested.

- Give engineers code they merged months ago and time how fast they can safely change it, split by whether they wrote or generated it. That measures the half-life $$h$$, which the model currently just assumes.
- Put reviewers on AI output with planted mistakes at different rates of correctness. My prediction is that detection drops as the tool improves.
- Give the same hint before or after the learner commits to a guess, and test a week later. If order makes no difference, the advice to guess first is wrong.
- Compare who last wrote each file with who can predict its behaviour. If they barely match, my map is measuring the wrong thing.

The programmers who ignored Laning's compiler were wrong about the tool and right that knowing has to live somewhere. A compiler earned the right to be trusted unread by being exact. A model has not, so for now the knowing has to stay with us, and it is worth choosing on purpose which parts of it we keep.

## References

1. <span id="ref-1"></span>J. Backus, "Programming in America in the 1950s: some personal impressions," 1976 conference paper, in *A History of Computing in the Twentieth Century*, Academic Press, 1980. <https://www.softwarepreservation.org/projects/FORTRAN/paper/Backus-ProgrammingInAmerica-1976.pdf>
2. <span id="ref-2"></span>Plato, *Phaedrus*, 275a, translated by Benjamin Jowett. <https://classics.mit.edu/Plato/phaedrus.1b.txt>
3. <span id="ref-3"></span>H. Abelson and G. J. Sussman with J. Sussman, *Structure and Interpretation of Computer Programs*, 2nd edition, MIT Press, 1996, section 3.3.1, figures 3.16 and 3.17. Licensed CC BY-SA 4.0. <https://mitp-content-server.mit.edu/books/content/sectbyfn/books_pres_0/6515/sicp.zip/full-text/book/book-Z-H-22.html>
4. <span id="ref-4"></span>B. du Boulay, T. O'Shea and J. Monk, "The black box inside the glass box: presenting computing concepts to novices," *International Journal of Man-Machine Studies* 14(3), 1981. <https://doi.org/10.1016/S0020-7373(81)80056-9>
5. <span id="ref-5"></span>R. Lister et al., "A multi-national study of reading and tracing skills in novice programmers," *Working Group Reports from ITiCSE*, 2004. <https://doi.org/10.1145/1044550.1041673>
6. <span id="ref-6"></span>Progmiscon, "A curated inventory of programming language misconceptions," Lugano Computing Education Research Lab, accessed September 2026. <https://progmiscon.org/>
7. <span id="ref-7"></span>J. Sajaniemi, "An empirical analysis of roles of variables in novice-level procedural programs," *Proc. IEEE Symposia on Human Centric Computing Languages and Environments*, 2002. <https://doi.org/10.1109/HCC.2002.1046340>
8. <span id="ref-8"></span>M. Kapur, "Productive failure in learning math," *Cognitive Science* 38(5), 2014. <https://doi.org/10.1111/cogs.12107>
9. <span id="ref-9"></span>S. A. Mathan and K. R. Koedinger, "Fostering the intelligent novice: learning from errors with metacognitive tutoring," *Educational Psychologist* 40(4), 2005. <https://doi.org/10.1207/s15326985ep4004_7>
10. <span id="ref-10"></span>S. Kalyuga, P. Ayres, P. Chandler and J. Sweller, "The expertise reversal effect," *Educational Psychologist* 38(1), 2003. <https://doi.org/10.1207/S15326985EP3801_4>
11. <span id="ref-11"></span>E. Bonawitz, P. Shafto, H. Gweon, N. D. Goodman, E. Spelke and L. Schulz, "The double-edged sword of pedagogy: instruction limits spontaneous exploration and discovery," *Cognition* 120(3), 2011. <https://doi.org/10.1016/j.cognition.2010.10.001>
12. <span id="ref-12"></span>A. T. Corbett and J. R. Anderson, "Knowledge tracing: modeling the acquisition of procedural knowledge," *User Modeling and User-Adapted Interaction* 4, 1995. <https://doi.org/10.1007/BF01099821>
13. <span id="ref-13"></span>J. Becker et al., "Measuring the impact of early-2025 AI on experienced open-source developer productivity," METR, July 2025. <https://arxiv.org/abs/2507.09089>
14. <span id="ref-14"></span>METR, "We are changing our developer productivity experiment design," METR blog, 24 February 2026. <https://metr.org/blog/2026-02-24-uplift-update/>
15. <span id="ref-15"></span>S. Sankaranarayanan, "Mitigating 'Epistemic Debt' in Generative AI-Scaffolded Novice Programming using Metacognitive Scripts," arXiv preprint, 2026. <https://arxiv.org/abs/2602.20206>
16. <span id="ref-16"></span>P. Naur, "Programming as theory building," *Microprocessing and Microprogramming* 15(5), 1985. <https://doi.org/10.1016/0165-6074(85)90032-8>
17. <span id="ref-17"></span>I. Unceta, P. Subías-Beltrán and O. Pujol, "The epistemic debt of generative AI," *Nature Machine Intelligence*, 2026. <https://doi.org/10.1038/s42256-026-01294-w>
18. <span id="ref-18"></span>W. Cunningham, "The WyCash portfolio management system," OOPSLA '92 experience report, 1992. <https://doi.org/10.1145/157709.157715>
19. <span id="ref-19"></span>U.S. Securities and Exchange Commission, "In the Matter of Knight Capital Americas LLC," Release No. 34-70694, 16 October 2013. <https://www.sec.gov/litigation/admin/2013/34-70694.pdf>
20. <span id="ref-20"></span>T. D. LaToza, G. Venolia and R. DeLine, "Maintaining mental models: a study of developer work habits," *Proc. ICSE*, 2006. <https://doi.org/10.1145/1134285.1134355>
21. <span id="ref-21"></span>A. J. Ko, R. DeLine and G. Venolia, "Information needs in collocated software development teams," *Proc. ICSE*, 2007. <https://doi.org/10.1109/ICSE.2007.45>
22. <span id="ref-22"></span>J. Aranda and G. Venolia, "The secret life of bugs: going past the errors and omissions in software repositories," *Proc. ICSE*, 2009. <https://doi.org/10.1109/ICSE.2009.5070530>
23. <span id="ref-23"></span>M. M. Lehman, "On understanding laws, evolution, and conservation in the large-program life cycle," *Journal of Systems and Software* 1, 1980. <https://doi.org/10.1016/0164-1212(79)90022-0>
24. <span id="ref-24"></span>L. Argote, S. L. Beckman and D. Epple, "The persistence and transfer of learning in industrial settings," *Management Science* 36(2), 1990. <https://doi.org/10.1287/mnsc.36.2.140>
25. <span id="ref-25"></span>F. P. Brooks, "No silver bullet: essence and accidents of software engineering," *Proc. IFIP Congress*, 1986, reprinted in *IEEE Computer* 20(4), 1987. Link is the IFIP text. <https://worrydream.com/refs/Brooks-NoSilverBullet.pdf>
26. <span id="ref-26"></span>L. Bainbridge, "Ironies of automation," *Automatica* 19(6), 1983. <https://doi.org/10.1016/0005-1098(83)90046-8>
27. <span id="ref-27"></span>Bureau d'Enquêtes et d'Analyses (BEA), presentation of the final report on the accident to flight AF 447, 5 July 2012. <https://bea.aero/fileadmin/uploads/tx_elyextendttnews/presentation.rapport.final.05juillet2012.en_04.pdf>
28. <span id="ref-28"></span>L. Onnasch, C. D. Wickens, H. Li and D. Manzey, "Human performance consequences of stages and levels of automation: an integrated meta-analysis," *Human Factors* 56(3), 2014. <https://doi.org/10.1177/0018720813501549>
29. <span id="ref-29"></span>R. Parasuraman and D. H. Manzey, "Complacency and bias in human use of automation: an attentional integration," *Human Factors* 52(3), 2010. <https://doi.org/10.1177/0018720810376055>
30. <span id="ref-30"></span>K. Budzyń et al., "Endoscopist deskilling risk after exposure to artificial intelligence in colonoscopy: a multicentre, observational study," *Lancet Gastroenterology and Hepatology* 10(10), 2025. <https://doi.org/10.1016/S2468-1253(25)00133-5>
31. <span id="ref-31"></span>L. Dahmani and V. D. Bohbot, "Habitual use of GPS negatively impacts spatial memory during self-guided navigation," *Scientific Reports* 10, 2020. <https://doi.org/10.1038/s41598-020-62877-0>
32. <span id="ref-32"></span>R. Hembree and D. J. Dessart, "Effects of hand-held calculators in precollege mathematics education: a meta-analysis," *Journal for Research in Mathematics Education* 17(2), 1986. <https://doi.org/10.2307/749255>
33. <span id="ref-33"></span>E. F. Risko and S. J. Gilbert, "Cognitive offloading," *Trends in Cognitive Sciences* 20(9), 2016. <https://doi.org/10.1016/j.tics.2016.07.002>
34. <span id="ref-34"></span>E. W. Dijkstra, "The humble programmer," ACM Turing Lecture, 1972, EWD340. <https://www.cs.utexas.edu/~EWD/transcriptions/EWD03xx/EWD340.html>
