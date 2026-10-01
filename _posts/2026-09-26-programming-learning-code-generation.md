---
title: "Programming, learning, and code generation"
description: "When code costs almost nothing to produce, what do people still need to know to stay in control of it? Evidence inflation, epistemic debt, and how much code a team can know."
date: 2026-09-26 12:00:00 +04:00
image:
  path: assets/img/prog-learning/banner.jpg
  alt: "Two women operating ENIAC, U.S. Army photograph, public domain"
categories: [Programming]
tags: [Learning, Code Generation, Software Engineering, AI]
math: true
---

two posts on this blog never showed up on the site. the build log says why:

```text
Skipping: _posts/2025-09-2-c-day1.md has a future date
```

i asked an AI assistant and it blamed the filename, said the day in `2025-09-2` isn't zero-padded. nope. inside the file the front matter says `date: 2095-09-2`, jekyll trusts that over the filename, and a post from the future doesn't get published. the other one says `2079`. the assistant never opened the file. it answered from what files usually look like.

that's a tiny bug but it has the whole shape of this post. the answer looked right, it was fluent, and nothing behind it connected to the actual system. code generation made answers like that basically free. so the question i care about isn't whether machines can write code, they obviously can. it's this: **as the cost of producing code goes to zero, what do people still have to know to stay in control of the systems that code builds?**

i'll build an answer in four steps. first, what "being in control" actually means, which i'll call epistemic control. second, why the usual evidence that someone has it (a correct answer, a working program) stops working once a machine can produce that evidence, which i'll call evidence inflation. third, what piles up when nobody holds the knowledge behind deployed code, which other people already named epistemic debt. fourth, a small model of how much code a team can actually know, which turns out to have a ceiling you can write down. along the way there are predictions that could be wrong, and the last section says how to test them.

(the banner is a public-domain army photo of two women programming ENIAC around 1946 [\[1\]](#ref-1). the people who knew how that machine worked were the ones plugging the cables, which fits.)

## Epistemic control

trace this before you run it. what do the two prints show?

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

```text
[1, 2, 3]
[0, 0, 0]
```

`reset` points its own local name at a new list and the caller's list doesn't change; `clear` changes the list both names point to. if you think a variable is a box holding a value you'll get one of these wrong, and you might have passed every exercise so far anyway. SICP drew the difference decades ago, same printed list, two different structures underneath:

![SICP figure 3.16: z1 formed by (cons x x)](/assets/img/prog-learning/sicp-sharing.gif)
_Figure 1. SICP figure 3.16: `z1`, built with `(cons x x)`. both halves point at the same list. From Abelson and Sussman [\[2\]](#ref-2), CC BY-SA 4.0._

![SICP figure 3.17: z2 formed from two separate lists](/assets/img/prog-learning/sicp-copies.gif)
_Figure 2. SICP figure 3.17: `z2`, built from two separate lists that print the same. change one and the other doesn't move. From [\[2\]](#ref-2), CC BY-SA 4.0._

du boulay, o'shea and monk called the thing in your head the **notional machine**, "the idealized model of the computer implied by the constructs of the programming language" [\[3\]](#ref-3). later du boulay listed understanding it, and how the real machine relates to it, as one of the main places novices get stuck, with assignment as his example [\[4\]](#ref-4), and sorva argues courses should teach it on purpose [\[5\]](#ref-5). beginners mostly can't run theirs: in a multi-national study, 941 students at 12 institutions in 7 countries did 12 questions on tracing or completing short programs, and of the 556 who answered all 12, 23% got 4 or less [\[6\]](#ref-6). the wrong models are specific enough to catalogue, progmiscon lists 247 misconceptions across 58 concepts in Java, Python, JavaScript and Scratch [\[7\]](#ref-7).

"mental model" is too vague to argue with though, so i'd split it. knowing a piece of code means at least four different things:

- **execution**: what happens. `reset(b)` leaves `b` alone.
- **cause**: why it happens. assignment rebinds a name, slice assignment mutates the object.
- **counterfactual**: what would happen if something changed. if `board` came from a default argument, the second call would see the first call's data.
- **design**: why it was written this way and not another. maybe `clear` exists because three other modules hold references to the same board.

these layers sit on top of each other: syntax, the language's semantics, the runtime, the architecture of the system, and finally the organization that decides what the system is for. a beginner fails at the bottom layers. a senior engineer joining a new company fails at the top ones. the open question for AI is at which layer its help starts replacing the model instead of feeding it.

experts carry structure beginners can't see. sajaniemi noticed experienced programmers read variables by what they do:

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

in his 2002 analysis of 109 novice-level programs, nine roles covered 99% of the variables [\[8\]](#ref-8); textbooks, he pointed out, usually describe two, the counter and the temporary. when 91 first-semester students were taught the normal way, with the roles, or with the roles plus an animator, the normal-way group wrote fewer program summaries connecting the code to the problem it solved [\[9\]](#ref-9). a beginner sees `prev` as a name. someone experienced sees a follower and checks what it holds on the first loop, which is the counterfactual layer working.

so the definition the rest of the post uses: **epistemic control** over a system means you know what it is supposed to do, why you believe it does that, under which assumptions, and what evidence would show you're wrong. that covers learning, debugging, review, maintenance and supervising AI with one idea, and it's measurable in principle: give someone a change to a system and see how far they can predict its consequences before needing help. i'll call that their counterfactual depth. memorized explanations have almost none; a real model has a lot.

## How the model gets built

the model gets built by a loop: predict, act, observe, notice the error, revise. every tool you use while coding removes some link of that loop. a debugger can remove the "observe" step's cost while leaving prediction to you, or you can watch it instead of predicting. autocomplete removes typing. stack overflow removes the search for a pattern. an AI agent can remove all five links at once, which is the new thing. the question is never "tool or no tool", it's which links stay with the human.

kapur's work shows what happens inside that loop [\[10\]](#ref-10). try this version of his task before reading on: three players, six games each, who is most consistent?

```text
Ana:   14 15 15 16 15 15
Bilal:  8 22 15 15 15 15
Chen:  10 12 14 16 18 20
```

people's first ideas are usually the range, the total distance from the average, something like the average distance. computing them takes a few lines ([`consistency.py`](/assets/code/prog-learning/consistency.py)):

```text
         range  sum dev    MAD     SD
Ana          2        0   0.33   0.58
Bilal       14        0   2.33   4.04
Chen        10        0    3.0   3.42
```

all three average 15. "add up the distances" dies instantly, they always cancel to zero. the rest disagree: range says Chen is steadier than Bilal, mean absolute deviation says the opposite, and standard deviation sides with the range. to choose you have to decide what "consistent" means, is one crazy game worse than a slow drift? that decision is the concept. in kapur's randomized study, ninth-graders in india who hadn't learned standard deviation spent an hour on a problem like this and an hour on instruction, only the order differed. the struggle-first group found no correct method at all, did about the same on procedure afterwards, and did much better on concepts (6.33 vs 3.84 out of 10) and transfer (5.37 vs 3.11). a second study added a group that critiqued other students' failed attempts instead of making their own; it beat direct instruction on concepts only and did worse than the kids who made the failures themselves.

that last detail is the mechanism i care about. seeing a wrong idea fail isn't the same as having your own idea fail. my hypothesis, borrowed loosely from predictive-processing theories of learning and not something kapur tested: the learning happens at the **prediction error**, the moment a specific belief you committed to gets contradicted. no commitment, no error, no update. schwartz and bransford's data fits that [\[11\]](#ref-11): students who analyzed contrasting cases before a lecture made 43.8% of the possible predictions on a later task, vs 14.6% for students who summarized first and 16.7% for students who analyzed twice and skipped the lecture. and their first experiment shows why nobody notices this in normal teaching: recognition of the concepts was near ceiling, 93%, in both groups, and only the case group actually used them a week later.

if that's right it gives a sharper rule than "AI sometimes helps": **help should arrive after the learner has committed to a specific enough prediction that being wrong updates something.** help that arrives before the commitment removes the error that would have done the teaching. that's a claim about timing, and the older feedback research is consistent with timing being the variable that counts. kulik and kulik's review of 53 studies found classroom studies mostly favoring immediate feedback and experiments on learning test content mostly favoring delayed [\[12\]](#ref-12); butler and winne put the learner's own monitoring at the center of feedback [\[13\]](#ref-13); shute's review recommends feedback after an attempt rather than mid-thought [\[14\]](#ref-14). and mathan and koedinger's tutor is the cleanest example [\[15\]](#ref-15): a version that let learners make reasonable errors and then guided them to catch them produced deeper conceptual understanding and better transfer and retention than one that judged every step against an expert model. the authors say it wasn't about delay, it was about making error detection part of the skill.

the other side is just as solid. a novice can waste hours searching without ever seeing the structure, which is why worked examples help beginners, and help that works for novices stops working as they improve: "instructional techniques that are highly effective with inexperienced learners can lose their effectiveness and even have negative consequences when used with more experienced learners" [\[16\]](#ref-16). so the useful distinction isn't help vs no help, it's **search reduction vs reasoning substitution**. a hint that kills 90% of the irrelevant hypotheses can speed learning up. a finished causal chain skips it. van merriënboer and de croock's completion tasks [\[17\]](#ref-17), renkl's fading [\[18\]](#ref-18) and koedinger and aleven's assistance dilemma [\[19\]](#ref-19) are all ways of controlling exactly that line.

worked examples also show why "the AI gave a worked example" doesn't settle anything. chi and colleagues found the best problem solvers made 15.3 explanations per example and the worst made 2.8, on the same examples [\[20\]](#ref-20); that's 8 students grouped afterwards, so a correlation. a later experiment got closer to cause [\[21\]](#ref-21): twenty-four eighth-graders read a 101-sentence text, the 14 prompted to explain each sentence gained 32% from pretest to posttest and the 10 who read it twice gained 22%, with the caveats that the prompted ones studied about twice as long and assignment wasn't described as random. the text doesn't teach. what you do with it does.

there's one more failure mode, and it's the one i think is most specific to AI. bonawitz and colleagues gave 85 preschoolers a toy with four hidden functions [\[22\]](#ref-22). when an adult demonstrated one function like a teacher would, the kids found on average 0.72 of the other three, vs 1.15 to 1.3 in the other conditions. instruction shrinks the space of hypotheses you consider. that's what you want when the space is mostly noise. it's bad when it throws away the hypothesis that was right. a confident, specific AI explanation is about the strongest version of this there is, so my guess is the biggest educational risk isn't wrong answers, it's **premature collapse of the search**: one plausible explanation becomes the obvious one before you've considered the alternatives. the jekyll answer at the top is that in miniature.

peer instruction is a classroom design that fights it, students commit to an answer to a conceptual question before discussing it and before the explanation [\[23\]](#ref-23). in the physics course crouch and mazur report on, the normalized gain on the Force Concept Inventory went from 0.25 under traditional teaching in 1990 (121 students) to 0.49 in the first peer instruction year (177), different years and no 1990 pretest, so read it carefully. the `reset`/`clear` puzzle above is a question of that kind.

## Evidence inflation

every way we check whether someone knows something is an output that used to be expensive to produce without the knowledge: a correct answer, a working program, a merged PR, a decent explanation. when something else can produce the output cheaply, two things split apart that used to travel together. the **artifact** can still be excellent evidence that the program works. it becomes weak evidence that the **author** understands it. i'd call the first artifact validity and the second author validity, and AI mostly destroys the second while leaving the first alone.

knowledge tracing makes this precise. corbett and anderson's tutor tracks each skill with four numbers, the chance it's already known, the chance of learning it each step, and the chances of a lucky guess and a slip, updates with bayes' rule after every attempt, and calls the skill mastered at 0.95 [\[24\]](#ref-24). it's bloom's mastery learning turned into arithmetic [\[25\]](#ref-25). a dozen-line version ([`bkt.py`](/assets/code/prog-learning/bkt.py), parameters illustrative):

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

```text
struggles, then gets it    [0.176, 0.172, 0.561, 0.267, 0.678, 0.919, 0.984, 0.997]  mastered at attempt 7
right every time           [0.6, 0.89, 0.977, 0.996, 0.999, 1.0, 1.0, 1.0]  mastered at attempt 3
```

the model has a quiet assumption baked into its observation step: the answers come from the student. beck and colleagues already extended knowledge tracing to ask whether tutor help helps [\[26\]](#ref-26), so modelling help isn't new. what changes with AI is that the help is invisible. say an unseen assistant supplies the right answer with probability $$a$$. then

$$
P(\text{right} \mid \text{knows}) = a + (1-a)(1-S), \qquad P(\text{right} \mid \text{doesn't}) = a + (1-a)\,G .
$$

two things follow. first, set $$G' = a + (1-a)G$$ and $$S' = (1-a)S$$ and you get a model with no assistant that gives every answer sequence exactly the same probability, so from answers alone you **can't tell** a student with a helper from a student who is just a good guesser. the script checks it ([`hidden_assistance.py`](/assets/code/prog-learning/hidden_assistance.py)): for a random sequence, both versions give a likelihood of 1.847e-06 for a knower and 4.794e-04 for a non-knower. second, the ratio between those two probabilities, which is what makes a correct answer evidence at all, goes to 1 as $$a$$ goes to 1. in information terms, one answer about a skill with a 50/50 prior carries:

```text
assistance 0.00   ratio 4.50   0.397 bits
assistance 0.50   ratio 1.58   0.141 bits
assistance 0.90   ratio 1.08   0.023 bits
assistance 1.00   ratio 1.00   0.000 bits
```

and a tutor that doesn't know about the assistant gets fooled almost completely. among 10,000 simulated students who never learned the skill but got answers from an assistant 80% of the time, plain knowledge tracing declared 93.0% of them mastered after 8 attempts. so the honest result is: **once assistance is hidden, correctness can't identify competence.** no amount of extra correct answers fixes that. you need observations the assistant can't cheaply fake.

psychometrics has a name for the bigger version. a test compares people fairly only if the relation between the hidden trait and the observed score is the same across the groups being compared, which meredith formalized as measurement invariance [\[27\]](#ref-27). generative AI breaks that relation between eras. a take-home project from 2019 and one from 2026 can look identical and measure different things. so prediction #1: take-home programming assignments lose most of their power to predict proctored performance, worst in courses that never changed their assignments.

the same problem turns up inside your own head. METR's randomized study gave 16 experienced open-source developers 246 tasks from large repos [\[28\]](#ref-28). with AI allowed, tasks took 19% longer, confidence interval 2% to 39% longer, while the developers had forecast a 24% speedup and still believed afterwards they'd been 20% faster:

![METR: forecasts and estimates of AI speedup vs the observed result](/assets/img/prog-learning/metr-forecast.png)
_Figure 3. METR's figure: forecasts by economists, ML experts and the developers, the developers' estimate after the study, and the observed change in completion time. From Becker et al. [\[28\]](#ref-28), CC BY 4.0._

the feeling of being fast is another output that stopped tracking what it used to track. (don't read the headline as "AI makes devs slower" though: in february 2026 METR changed its design after 30% to 50% of developers said they'd held back tasks they didn't want to do without AI, and the new estimates, 18% faster for returning devs and 4% faster for new ones, have confidence intervals that include no effect [\[29\]](#ref-29).)

so which observations still carry information? the obvious answer was "make them explain the code", and that's been tested now. sankaranarayanan ran 78 novices, 26 per condition: manual, unrestricted AI, and AI with an "explanation gate" that made them explain generated code back before they could use it [\[30\]](#ref-30). both AI groups beat the manual group on getting the thing working. then the AI was switched off and everyone had to fix a planted race-condition bug: 69% of the manual group fixed it, 23% of the unrestricted group, and 62% of the gated group. that's an unreviewed preprint from one two-hour session, so it's suggestive, not settled. but there's a catch inside it: 62% of the rejected explanations were tautological, students repeating the AI's words or variable names without explaining causes. explanations can be generated too. explanation is not automatically a stronger signal than code.

what's harder to fake is anything that requires running your own model forward: predict the output before execution, say exactly which lines become wrong if one assumption changes, find the input that breaks a near-miss, repair a failure you've never seen. rahe and maalej's students show the opposite pattern [\[31\]](#ref-31): on one exercise built so the chatbot would mostly fail (8.8% of its solutions were correct), 23 of 37 students used it, 39.1% of their first prompts asked it to just solve the task, and the most common pattern was paste, fail, ask for a fix, with no student asking why their own solution failed. and transfer was always the honest test: knowledge tied tightly to one context transfers less [\[32\]](#ref-32), so ask for the smallest truck capacity that ships packages in order within some number of days and see if anyone notices it's binary search. the general shape is **interactive evidence**: competence shows up in how someone handles a sequence of adaptive challenges, not in any single artifact.

## Epistemic debt

scale the model up from one student to a team. peter naur argued in 1985 that what a team builds isn't really the code, it's a theory of how the problem and the program match, and it lives in the programmers [\[33\]](#ref-33). his main example: a compiler handed from one group to another with full documentation, where the new group's extensions were patches that "destroyed its power and simplicity", and about 10 years later the structure had been "made entirely ineffective". the four layers from the first section are what that theory is made of: execution, cause, counterfactual, design. plus some things that only live at team scale: rejected alternatives, environmental assumptions, failure history, who wanted what.

when deployed behavior isn't backed by that theory in anyone's head, you have **epistemic debt**. i didn't invent the term. ionescu and colleagues used it in 2019 for technical ignorance in smart manufacturing [\[34\]](#ref-34), unceta and colleagues define it for generative AI as the gap between what authors present and what they can defend, growing as work is built on top [\[35\]](#ref-35), and the preprint above measures it directly in novice programmers. it's different from technical debt. cunningham's original metaphor is about code: "shipping first time code is like going into debt", and "every minute spent on not-quite-right code counts as interest on that debt" [\[36\]](#ref-36). epistemic debt is about people. clean, well-tested code can be epistemically opaque to everyone who maintains it, which means AI can plausibly **lower technical debt while raising epistemic debt** at the same time: tidier code that fewer people understand.

knight capital is what the interest payment can look like [\[37\]](#ref-37). on 1 august 2012 knight deployed new trading code that reused a flag that used to switch on an old function called power peg, unused for many years but still present and callable. seven of eight servers got the new code. the eighth didn't, so orders with the reused flag woke up power peg, which fired millions of orders in about 45 minutes, and knight lost more than $460 million. the code knew what the flag did. nobody held the theory that the flag still meant something on a server running the old version.

where does that theory live normally? latoza, venolia and deline surveyed microsoft developers (157 and 187 responses) and interviewed 11; 66% called understanding the rationale behind code a serious problem, and many teams had an informal "team historian" [\[38\]](#ref-38). ko, deline and venolia watched 17 developers and found the information they most often had to put off was why code was written a certain way, what it was supposed to do and what caused some state, because the only source was an unavailable colleague [\[39\]](#ref-39). aranda and venolia reconstructed 10 bug histories by interviewing 26 people and found the repository records gave "incomplete and often erroneous accounts" [\[40\]](#ref-40). and the theory gets rebuilt by investigating: robillard and colleagues watched 5 developers change jEdit, a 65 KLOC editor, and the 2 who succeeded built a picture of the structure first and searched along it while the others skimmed and guessed (they were also the more experienced pair) [\[41\]](#ref-41); sillito and colleagues catalogued 44 kinds of question developers ask while doing it [\[42\]](#ref-42).

METR's screen recordings show where AI changes that work:

![METR: percentage of time per activity with and without AI](/assets/img/prog-learning/metr-time.png)
_Figure 4. METR's figure: share of time per activity in labeled screen recordings, AI-disallowed vs AI-allowed. From [\[28\]](#ref-28), CC BY 4.0._

reading and searching shrank. that's the activity where naur's theory gets built.

human-written code was never automatically understood though, and that objection makes the argument stronger instead of weaker. lots of human code was always copied, cargo-culted, inherited from someone who left, or forgotten by its own author. so it helps to name the states code can be in: authored and understood, authored but forgotten, generated and understood, generated and reviewed, generated and never assimilated. AI didn't invent theoryless code. it raises the rate at which you can produce it, and it removes something manual implementation leaves behind for free, which i'd call **experiential residue**: the failed attempts, discovered constraints and rejected alternatives you carry around after building a thing yourself. finished generated code doesn't come with any of that.

the fix people reach for is "document everything", and i don't think that works either. record every thought an agent had and you get a second unreadable codebase made of explanations. the real problem is choosing what to keep, which i'd call **rationale compression**: keep the smallest amount that lets someone reconstruct the decision later. my guess at what has the highest future value: unstable assumptions, rejected alternatives, surprising invariants, external constraints, and the edge cases that once broke things. for the bill-splitting bug further down that looks like:

```text
Split bills in integer cents; give the remainder to the first diners

Constraint: shares must sum exactly to the total (found by a property
test; the earlier float version lost or added a cent).
Rejected: rounding each share and adjusting the last one, because the
last diner could end up paying noticeably more than the others.
Assumes: amounts under 10^9 cents; one currency per bill.
Written by: coding agent, reviewed by a human who read the property test.
```

on this blog the debt is tiny and visible:

```text
$ git log -S '2095' --format='%h %an %ad %s' --date=short -- _posts/2025-09-2-c-day1.md
7e5f16f Abdulrahman Tamim 2026-01-25 Update date in C programming post
```

the code knows the date, the history knows i changed it and when, and the reason is only in my head. that's the easy case, i'm still here to ask.

the same thing runs outward through dependencies. mockus and colleagues found that in apache 15 of 388 contributors made over 83% of the changes and 88% of the added lines, but only 66% of the fixes to reported problems, while mozilla had larger core teams of 22 to 35 people with more formal ownership [\[43\]](#ref-43). a mature dependency is mostly problem history held by a small group, and left-pad showed what that means: in march 2016 one developer unpublished his kik package and 272 others, left-pad among them, and many thousands of projects broke [\[44\]](#ref-44). what people depended on was one person's decision to keep publishing. so i'd measure **ownership concentration** not by who authored a file but by **epistemic ownership**: who can predict its behavior, explain its rationale, change it safely and diagnose it when it fails, and what fraction of the critical parts have exactly one such person.

parnas and conway add the structural layer. parnas argued each module should hide a design decision that's difficult or likely to change, so a module boundary is a bet on the future [\[45\]](#ref-45); conway noticed organizations "are constrained to produce designs which are copies of the communication structures of these organizations" [\[46\]](#ref-46). a speculation i'd like to see tested: agents make module and team boundaries cheap to cross when writing code, so architecture may get easier to cross **syntactically** while staying just as expensive to cross **cognitively**. the dependency graph drifts away from the team's communication graph, and the cost shows up later as coordination nobody planned for.

## How much code a team can know

lehman saw the core of this in long-lived systems: one of his laws of software evolution, conservation of familiarity, says the content of successive releases stays statistically invariant, because every release forces the people on the system to get familiar with it again, with effort growing at least quadratically with release size [\[47\]](#ref-47). argote and colleagues measured the other half in factories: knowledge built up through production "depreciates rapidly", and cumulative output overstates how long learning persists [\[48\]](#ref-48). put those together and you can write a tiny model.

each week $$G$$ units of new code arrive. the team can turn at most $$A$$ units of not-yet-understood code into understood code. a fraction $$\delta$$ of what is understood gets lost each week, through people leaving, memory fading and the code drifting under them. call the understood stock $$K$$ and the unassimilated stock $$D$$:

$$
K_{t+1} = (1-\delta)\,K_t + A_t, \qquad D_{t+1} = D_t + G_t - A_t + \delta K_t, \qquad A_t \le A .
$$

when there's a backlog, $$A_t = A$$ every week and $$K$$ settles where gains equal losses:

$$
K^{*} = \frac{A}{\delta} = \frac{A\,h}{\ln 2},
$$

where $$h$$ is the half-life of the team's knowledge, how long until half of what they understood about a subsystem is gone. that's the cleanest answer i know to "how much code can a team know": **its assimilation rate divided by its forgetting rate.** the generation rate isn't in it. generating faster doesn't lower the ceiling, it just gets you to the point where the backlog starts sooner. while the team understands faster than it writes ($$A > G$$), it keeps up until the understood stock reaches $$(A - G)/\delta$$, then a backlog starts and never closes.

running it with made-up but plausible numbers (units per week, knowledge half-life 26 weeks unless stated) ([`assimilation.py`](/assets/code/prog-learning/assimilation.py)):

```text
case                                  cap A/d  backlog from wk  understood yr1    yr5
writing slower than understanding       37510               32            85%    24%
same team, generation x3                37510                3            30%     8%
x3, less residue (half-life 13 wk)      18755                3            19%     4%
x3, assimilation x2                     75020               14            60%    16%
```

three things in that table matter more than the numbers themselves. even the team that writes slower than it understands ends up understanding a shrinking share, because the model never deletes code, and that's lehman's point in arithmetic (deleting code is the one thing that lowers $$G$$ below zero, which is a decent argument for deleting code). tripling generation doesn't change the ceiling, it moves the start of the backlog from week 32 to week 3. and the two ways AI could change the ceiling itself are through $$A$$ and $$h$$: if reviewing generated code is slower per unit than writing it, $$A$$ drops; if less experiential residue means faster forgetting, $$h$$ drops. the third row halves the half-life and the ceiling halves with it.

now the attack on my own equation, because it deserves one. first, "units of code" is fake. what the team has to know is structure, not lines, and a small system with dense hidden dependencies can be harder to know than a big one with stable interfaces. second, documentation looks like it should move code from $$D$$ to $$K$$ for free, and i don't think it does: a document isn't understanding, it's a cheaper way to rebuild understanding later, so it mostly raises $$h$$ rather than adding to $$K$$. third, the model treats knowledge as one pool, but epistemic ownership is lumpy, and the real risk is the critical subsystem understood by one person with a short half-life. none of that rescues the conclusion that faster generation is free, it just says the units need care.

brooks gives the reason the bottleneck is here at all [\[49\]](#ref-49): the essential difficulty is "the specification, design, and testing of this conceptual construct, not the labor of representing it", and tools remove accidental work. code generation is a great tool for the labor of representing, so it speeds up the part that was never the bottleneck and floods the part that was. rich and waters made the same point about automatic programming in 1988, "at best, requirements are only approximations" [\[50\]](#ref-50). you can see it in one function. ask a model to split a restaurant bill ([`split_bill.py`](/assets/code/prog-learning/split_bill.py), [`test_split_bill.py`](/assets/code/prog-learning/test_split_bill.py)):

```python
def split_bill(total, people):
    share = round(total / people, 2)
    return [share] * people

def test_even_split():
    assert split_bill(90, 3) == [30.0, 30.0, 30.0]

def test_two_people():
    assert split_bill(50, 2) == [25.0, 25.0]
```

the tests pass. the requirement nobody wrote down, that the shares add up to the bill to the cent, fails the moment you hand it to hypothesis, which shrinks it to the smallest case:

```text
E       assert 2 == 1
E       Failing test case: test_shares_add_up(
E           cents=1,
E           people=2,
```

split 100 three ways and everyone pays 33.33, a cent short. and i'd push back on brooks a little too: if agents start doing real specification and design work, then some of what he called essential stops being exclusively human. what i think stays human is narrower and harder: deciding what the system is for, judging tradeoffs between people's interests, being responsible for it, and verifying it when the specification is incomplete. that's epistemic control again, from the other end.

DORA's surveys see the same split at team scale. in the 2024 report each 25% increase in AI adoption was associated with an estimated 1.5% drop in delivery throughput and a 7.2% drop in stability [\[51\]](#ref-51), and in the 2025 survey of about 5,000 people AI adoption went with higher throughput and still lower stability [\[52\]](#ref-52). surveys can't separate teams that adopted AI because they were struggling from teams that adopted it because they were doing well, so i trust them less than an experiment, but "faster and less stable" is exactly what a falling share of understood code would predict.

## Supervision and skill

if the model is right, what's left for humans is supervision, and supervision has its own physics. bainbridge wrote in 1983, about industrial process control, that manual skills "deteriorate when they are not used", that the operator is called in exactly when automation hits something it can't handle, and that "by taking away the easy parts of his task, automation can make the difficult parts ... more difficult" [\[53\]](#ref-53). endsley and kiris tested a version with a car-navigation decision task at five levels of automation, and when the automation failed, people who'd worked with more of it had lower situation awareness and took longer to decide [\[54\]](#ref-54).

onnasch, wickens, li and manzey later pooled 18 experiments [\[55\]](#ref-55). higher degrees of automation clearly improved routine performance, and hurt performance when the automation failed and hurt situation awareness. the part that maps straight onto coding: the costs showed up mostly when automation crossed from **supporting information analysis** to **supporting action selection**. for code, that's roughly the line between an AI that tells you where to look and an AI that writes the fix. put that next to parasuraman and manzey's review, which found automation bias "cannot be prevented by training or instructions" [\[56\]](#ref-56), and you get what i'd call the **reliability paradox of supervision**: as the model gets more accurate, routine results improve while the human's ability to catch its rare errors decays, until the rare failure is the one nobody is equipped to see. prediction #2: reviewers of an AI that's right 99% of the time will miss more of its planted errors than reviewers of one that's right 90% of the time. if that holds, teams may need to inject deliberate near-misses into review just to keep the skill alive, the same way you'd fade support for a learner.

these words get used as if they mean the same thing and they don't: automation bias (following the aid's mistakes or missing what it doesn't flag), complacency (monitoring less because it's usually right), skill decay (losing a practised operation), situation-awareness loss (not knowing the current state when you're called in), and what i'd call model substitution (never building the model in the first place). a student who only ever used an agent has the last one, which is different from a senior engineer who has the third.

other fields already have data on which of these happens when. at four endoscopy centres in poland that started using AI to spot polyps, doctors' detection rate on colonoscopies done **without** the AI fell from 28.4% to 22.4% across 1443 patients, comparing the 3 months before and after it arrived [\[57\]](#ref-57). observational and short, so don't lean on the exact number, but it's bainbridge in a hospital. navigation shows the slow version:

![Dahmani and Bohbot, figure 1: the virtual navigation tasks](/assets/img/prog-learning/gps-fig1.png)
_Figure 5. The virtual navigation tasks used to measure spatial memory. From Dahmani and Bohbot [\[58\]](#ref-58), CC BY 4.0._

dahmani and bohbot found drivers with more lifetime GPS use had worse spatial memory when navigating without it, and in 13 people retested three years later, more GPS use in between went with a steeper decline:

![Dahmani and Bohbot, figure 6: longitudinal decline with GPS use](/assets/img/prog-learning/gps-fig6.png)
_Figure 6. Change in spatial memory over three years as a function of GPS use in that period, 13 retested participants. From [\[58\]](#ref-58), CC BY 4.0._

and then the counterexample that has to be taken seriously instead of mentioned in passing. hembree and dessart pooled 79 reports on calculators in school math in 1986, when everyone was sure calculators would ruin arithmetic, and found that, except in grade four, calculators used together with normal instruction improved average students' paper-and-pencil skills [\[59\]](#ref-59). if tools deskill, why didn't calculators?

my hypothesis is that the tool category is the wrong variable. what matters is the **substitution ratio**: the share of opportunities to perform an operation that get handed to the tool. calculator kids still did paper arithmetic in class, the calculator took a slice of the opportunities, not all of them. GPS drivers handed over nearly every navigation. the endoscopists handed over the searching. so the claim is that deskilling tracks substitution ratio more than hours of tool use, and the risk of handing an operation over grows with three things: how much of it you hand over, how bad it is when you can't do it yourself, and how many other abilities depend on it. that last one carries the most weight. some concepts are **keystones**: lose aliasing and you lose debugging, mutation reasoning, ownership, concurrency and API design along with it, while forgetting CSS syntax costs you a search. that's local decay vs structural decay. liu, fan and pan's study of a semester of undergrad java proposes something similar from interviews and logs, a split between domain mastery and tool mastery and two loops, one where the AI scaffolds the student's thinking and one where it takes the thinking over [\[60\]](#ref-60).

that also forces the question this argument usually dodges: **what should programmers deliberately stop knowing?** risko and gilbert define cognitive offloading as "the use of physical action to alter the information processing requirements of a task so as to reduce cognitive demand" [\[61\]](#ref-61), and everyone does it all day; it's part of thinking well. an argument against offloading without a theory of legitimate forgetting is incomplete. my criterion: keep a piece of knowledge inside your head when it recurs often, has high diagnostic value, transfers to many tasks, is costly to lack when things fail, or sits at the center of many dependencies. everything else can live in the tool. what's left is a **minimum autonomous competence set**, the smallest body of knowledge a programmer has to keep internally to supervise everything else safely. i don't think anyone knows what's in it yet. aliasing is in mine. i'm less sure about reading assembly, and i suspect my list is mostly a list of what i happened to learn, which is the problem with choosing keystones by intuition. they should come out of data: misconception catalogues, prerequisite graphs, which errors propagate into which tasks, and whether the same structure shows up across languages.

none of this says competence with a tool is fake. competence under augmentation is real competence, and for most professional work it's the competence that counts. the problem is what happens when the augmentation fails, lies, loses context, changes vendor or meets something it hasn't seen, and that's exactly when the minimum set gets tested.

## What would test this

everything above is either measured by someone else (and cited) or a claim of mine that could be wrong. these are the experiments that would decide the claims of mine:

- **time to independent modification.** randomly assign whether a change is generated or written by hand, then weeks later measure how long a second engineer takes to modify it successfully. my prediction #3 is that this is the first metric to slip in AI-heavy teams, months before incident counts move, because it's the assimilation rate showing up somewhere you can measure.
- **delayed reconstruction.** give engineers code they merged themselves months earlier and measure how fast they rebuild the model, split by whether they generated it. that's the half-life $$h$$ from the model, measured directly.
- **recognition, recall, reconstruction, transfer** as separate measures, because they make completely different demands and current studies mostly measure the first.
- **varied reliability.** put reviewers on AI output with planted errors at different base rates and see whether detection gets worse as the tool gets better. that's prediction #2, the reliability paradox.
- **substitution ratio vs usage time.** for one operation, vary the share of opportunities handed to the tool while holding total time constant, then test unaided performance later.
- **commit-before-help.** compare AI hints given before vs after the learner commits to a specific prediction, with a delayed test. that's the timing rule from the second section.
- **rationale compression.** delete different categories of historical information from a codebase and see which deletions stop new engineers from reconstructing the intended behavior.

as the cost of producing artifacts approaches zero, the artifacts stop telling us much about the people who shipped them. the question i'd want answered isn't how much code machines can write. it's which forms of human knowledge we have to keep to stay in epistemic control of the systems that code creates, and how fast a team can build that knowledge compared to how fast it now produces code.

## References

1. <span id="ref-1"></span>U.S. Army photograph, "Two women operating ENIAC," c. 1946, public domain, via Wikimedia Commons. <https://commons.wikimedia.org/wiki/File:Two_women_operating_ENIAC_(full_resolution).jpg>
2. <span id="ref-2"></span>H. Abelson and G. J. Sussman with J. Sussman, *Structure and Interpretation of Computer Programs*, 2nd edition, MIT Press, 1996, section 3.3.1, figures 3.16 and 3.17. Licensed CC BY-SA 4.0. <https://mitp-content-server.mit.edu/books/content/sectbyfn/books_pres_0/6515/sicp.zip/full-text/book/book-Z-H-22.html>
3. <span id="ref-3"></span>B. du Boulay, T. O'Shea and J. Monk, "The black box inside the glass box: presenting computing concepts to novices," *International Journal of Man-Machine Studies* 14(3), 1981. <https://doi.org/10.1016/S0020-7373(81)80056-9>
4. <span id="ref-4"></span>B. du Boulay, "Some difficulties of learning to program," *Journal of Educational Computing Research* 2(1), 1986. <https://doi.org/10.2190/3LFX-9RRF-67T8-UVK9>
5. <span id="ref-5"></span>J. Sorva, "Notional machines and introductory programming education," *ACM Transactions on Computing Education* 13(2), 2013. <https://doi.org/10.1145/2483710.2483713>
6. <span id="ref-6"></span>R. Lister et al., "A multi-national study of reading and tracing skills in novice programmers," *Working Group Reports from ITiCSE*, 2004. <https://doi.org/10.1145/1044550.1041673>
7. <span id="ref-7"></span>Progmiscon, "A curated inventory of programming language misconceptions," Lugano Computing Education Research Lab, accessed September 2026. <https://progmiscon.org/>
8. <span id="ref-8"></span>J. Sajaniemi, "An empirical analysis of roles of variables in novice-level procedural programs," *Proc. IEEE Symposia on Human Centric Computing Languages and Environments*, 2002. <https://doi.org/10.1109/HCC.2002.1046340>
9. <span id="ref-9"></span>J. Sajaniemi and M. Kuittinen, "An experiment on using roles of variables in teaching introductory programming," *Computer Science Education* 15(1), 2005. <https://doi.org/10.1080/08993400500056563>
10. <span id="ref-10"></span>M. Kapur, "Productive failure in learning math," *Cognitive Science* 38(5), 2014. <https://doi.org/10.1111/cogs.12107>
11. <span id="ref-11"></span>D. L. Schwartz and J. D. Bransford, "A time for telling," *Cognition and Instruction* 16(4), 1998. <https://doi.org/10.1207/s1532690xci1604_4>
12. <span id="ref-12"></span>J. A. Kulik and C.-L. C. Kulik, "Timing of feedback and verbal learning," *Review of Educational Research* 58(1), 1988. <https://doi.org/10.3102/00346543058001079>
13. <span id="ref-13"></span>D. L. Butler and P. H. Winne, "Feedback and self-regulated learning: a theoretical synthesis," *Review of Educational Research* 65(3), 1995. <https://doi.org/10.3102/00346543065003245>
14. <span id="ref-14"></span>V. J. Shute, "Focus on formative feedback," *Review of Educational Research* 78(1), 2008. <https://doi.org/10.3102/0034654307313795>
15. <span id="ref-15"></span>S. A. Mathan and K. R. Koedinger, "Fostering the intelligent novice: learning from errors with metacognitive tutoring," *Educational Psychologist* 40(4), 2005. <https://doi.org/10.1207/s15326985ep4004_7>
16. <span id="ref-16"></span>S. Kalyuga, P. Ayres, P. Chandler and J. Sweller, "The expertise reversal effect," *Educational Psychologist* 38(1), 2003. <https://doi.org/10.1207/S15326985EP3801_4>
17. <span id="ref-17"></span>J. J. G. van Merriënboer and M. B. M. de Croock, "Strategies for computer-based programming instruction: program completion vs. program generation," *Journal of Educational Computing Research* 8(3), 1992. <https://doi.org/10.2190/MJDX-9PP4-KFMT-09PM>
18. <span id="ref-18"></span>A. Renkl, R. K. Atkinson and C. S. Große, "How fading worked solution steps works: a cognitive load perspective," *Instructional Science* 32, 2004. <https://doi.org/10.1023/B:TRUC.0000021815.74806.F6>
19. <span id="ref-19"></span>K. R. Koedinger and V. Aleven, "Exploring the assistance dilemma in experiments with Cognitive Tutors," *Educational Psychology Review* 19(3), 2007. <https://doi.org/10.1007/s10648-007-9049-0>
20. <span id="ref-20"></span>M. T. H. Chi, M. Bassok, M. W. Lewis, P. Reimann and R. Glaser, "Self-explanations: how students study and use examples in learning to solve problems," *Cognitive Science* 13(2), 1989. <https://doi.org/10.1207/s15516709cog1302_1>
21. <span id="ref-21"></span>M. T. H. Chi, N. de Leeuw, M.-H. Chiu and C. LaVancher, "Eliciting self-explanations improves understanding," *Cognitive Science* 18(3), 1994. <https://doi.org/10.1207/s15516709cog1803_3>
22. <span id="ref-22"></span>E. Bonawitz, P. Shafto, H. Gweon, N. D. Goodman, E. Spelke and L. Schulz, "The double-edged sword of pedagogy: instruction limits spontaneous exploration and discovery," *Cognition* 120(3), 2011. <https://doi.org/10.1016/j.cognition.2010.10.001>
23. <span id="ref-23"></span>C. H. Crouch and E. Mazur, "Peer Instruction: ten years of experience and results," *American Journal of Physics* 69(9), 2001. <https://doi.org/10.1119/1.1374249>
24. <span id="ref-24"></span>A. T. Corbett and J. R. Anderson, "Knowledge tracing: modeling the acquisition of procedural knowledge," *User Modeling and User-Adapted Interaction* 4, 1995. <https://doi.org/10.1007/BF01099821>
25. <span id="ref-25"></span>B. S. Bloom, "Learning for mastery," *Evaluation Comment* 1(2), 1968. <https://eric.ed.gov/?id=ED053419>
26. <span id="ref-26"></span>J. E. Beck, K. Chang, J. Mostow and A. T. Corbett, "Does help help? Introducing the Bayesian Evaluation and Assessment methodology," *Intelligent Tutoring Systems*, LNCS 5091, 2008. <https://doi.org/10.1007/978-3-540-69132-7_42>
27. <span id="ref-27"></span>W. Meredith, "Measurement invariance, factor analysis and factorial invariance," *Psychometrika* 58(4), 1993. <https://doi.org/10.1007/BF02294825>
28. <span id="ref-28"></span>J. Becker et al., "Measuring the impact of early-2025 AI on experienced open-source developer productivity," METR, July 2025. <https://arxiv.org/abs/2507.09089>
29. <span id="ref-29"></span>METR, "We are changing our developer productivity experiment design," METR blog, 24 February 2026. <https://metr.org/blog/2026-02-24-uplift-update/>
30. <span id="ref-30"></span>S. Sankaranarayanan, "Mitigating 'Epistemic Debt' in Generative AI-Scaffolded Novice Programming using Metacognitive Scripts," arXiv preprint, 2026. <https://arxiv.org/abs/2602.20206>
31. <span id="ref-31"></span>C. Rahe and W. Maalej, "How do programming students use generative AI?," *Proceedings of the ACM on Software Engineering* 2(FSE), 2025. <https://doi.org/10.1145/3715762>
32. <span id="ref-32"></span>National Research Council, *How People Learn: Brain, Mind, Experience, and School*, expanded edition, chapter 3, "Learning and transfer," National Academy Press, 2000. <https://doi.org/10.17226/9853>
33. <span id="ref-33"></span>P. Naur, "Programming as theory building," *Microprocessing and Microprogramming* 15(5), 1985. <https://doi.org/10.1016/0165-6074(85)90032-8>
34. <span id="ref-34"></span>T. B. Ionescu, S. Schlund and C. Schmidbauer, "Epistemic debt: a concept and measure of technical ignorance in smart manufacturing," in *Advances in Human Factors and Systems Interaction*, Springer, 2019. <https://doi.org/10.1007/978-3-030-20040-4_8>
35. <span id="ref-35"></span>I. Unceta, P. Subías-Beltrán and O. Pujol, "The epistemic debt of generative AI," *Nature Machine Intelligence*, 2026. <https://doi.org/10.1038/s42256-026-01294-w>
36. <span id="ref-36"></span>W. Cunningham, "The WyCash portfolio management system," OOPSLA '92 experience report, 1992. <https://doi.org/10.1145/157709.157715>
37. <span id="ref-37"></span>U.S. Securities and Exchange Commission, "In the Matter of Knight Capital Americas LLC," Release No. 34-70694, 16 October 2013. <https://www.sec.gov/litigation/admin/2013/34-70694.pdf>
38. <span id="ref-38"></span>T. D. LaToza, G. Venolia and R. DeLine, "Maintaining mental models: a study of developer work habits," *Proc. ICSE*, 2006. <https://doi.org/10.1145/1134285.1134355>
39. <span id="ref-39"></span>A. J. Ko, R. DeLine and G. Venolia, "Information needs in collocated software development teams," *Proc. ICSE*, 2007. <https://doi.org/10.1109/ICSE.2007.45>
40. <span id="ref-40"></span>J. Aranda and G. Venolia, "The secret life of bugs: going past the errors and omissions in software repositories," *Proc. ICSE*, 2009. <https://doi.org/10.1109/ICSE.2009.5070530>
41. <span id="ref-41"></span>M. P. Robillard, W. Coelho and G. C. Murphy, "How effective developers investigate source code: an exploratory study," *IEEE Transactions on Software Engineering* 30(12), 2004. <https://doi.org/10.1109/TSE.2004.101>
42. <span id="ref-42"></span>J. Sillito, G. C. Murphy and K. De Volder, "Questions programmers ask during software evolution tasks," *Proc. FSE-14*, 2006. <https://doi.org/10.1145/1181775.1181779>
43. <span id="ref-43"></span>A. Mockus, R. T. Fielding and J. D. Herbsleb, "Two case studies of open source software development: Apache and Mozilla," *ACM Transactions on Software Engineering and Methodology* 11(3), 2002. <https://doi.org/10.1145/567793.567795>
44. <span id="ref-44"></span>npm, Inc., "kik, left-pad, and npm," npm blog, March 2016. <https://blog.npmjs.org/post/141577284765/kik-left-pad-and-npm>
45. <span id="ref-45"></span>D. L. Parnas, "On the criteria to be used in decomposing systems into modules," *Communications of the ACM* 15(12), 1972. <https://doi.org/10.1145/361598.361623>
46. <span id="ref-46"></span>M. E. Conway, "How do committees invent?," *Datamation*, April 1968. <https://www.melconway.com/Home/Committees_Paper.html>
47. <span id="ref-47"></span>M. M. Lehman, "On understanding laws, evolution, and conservation in the large-program life cycle," *Journal of Systems and Software* 1, 1980. <https://doi.org/10.1016/0164-1212(79)90022-0>
48. <span id="ref-48"></span>L. Argote, S. L. Beckman and D. Epple, "The persistence and transfer of learning in industrial settings," *Management Science* 36(2), 1990. <https://doi.org/10.1287/mnsc.36.2.140>
49. <span id="ref-49"></span>F. P. Brooks, "No silver bullet: essence and accidents of software engineering," *Proc. IFIP Congress*, 1986, reprinted in *IEEE Computer* 20(4), 1987. Link is the IFIP text. <https://worrydream.com/refs/Brooks-NoSilverBullet.pdf>
50. <span id="ref-50"></span>C. Rich and R. C. Waters, "Automatic programming: myths and prospects," *IEEE Computer* 21(8), 1988. <https://doi.org/10.1109/2.75>
51. <span id="ref-51"></span>DORA, *Accelerate State of DevOps Report 2024*, Google Cloud, 2024. <https://dora.dev/research/2024/dora-report/>
52. <span id="ref-52"></span>DORA, *2025 State of AI-assisted Software Development*, Google, 2025. <https://research.google/pubs/dora-2025-state-of-ai-assisted-software-development-report/>
53. <span id="ref-53"></span>L. Bainbridge, "Ironies of automation," *Automatica* 19(6), 1983. <https://doi.org/10.1016/0005-1098(83)90046-8>
54. <span id="ref-54"></span>M. R. Endsley and E. O. Kiris, "The out-of-the-loop performance problem and level of control in automation," *Human Factors* 37(2), 1995. <https://doi.org/10.1518/001872095779064555>
55. <span id="ref-55"></span>L. Onnasch, C. D. Wickens, H. Li and D. Manzey, "Human performance consequences of stages and levels of automation: an integrated meta-analysis," *Human Factors* 56(3), 2014. <https://doi.org/10.1177/0018720813501549>
56. <span id="ref-56"></span>R. Parasuraman and D. H. Manzey, "Complacency and bias in human use of automation: an attentional integration," *Human Factors* 52(3), 2010. <https://doi.org/10.1177/0018720810376055>
57. <span id="ref-57"></span>K. Budzyń et al., "Endoscopist deskilling risk after exposure to artificial intelligence in colonoscopy: a multicentre, observational study," *Lancet Gastroenterology and Hepatology* 10(10), 2025. <https://doi.org/10.1016/S2468-1253(25)00133-5>
58. <span id="ref-58"></span>L. Dahmani and V. D. Bohbot, "Habitual use of GPS negatively impacts spatial memory during self-guided navigation," *Scientific Reports* 10, 2020. <https://doi.org/10.1038/s41598-020-62877-0>
59. <span id="ref-59"></span>R. Hembree and D. J. Dessart, "Effects of hand-held calculators in precollege mathematics education: a meta-analysis," *Journal for Research in Mathematics Education* 17(2), 1986. <https://doi.org/10.2307/749255>
60. <span id="ref-60"></span>D. Liu, G. Fan and L. Pan, "Tool, tutor, or crutch?: A grounded theory of cognitive scaffolding and offloading in AI-assisted programming education," *International Journal of STEM Education* 13, article 10, 2026. <https://doi.org/10.1186/s40594-025-00592-w>
61. <span id="ref-61"></span>E. F. Risko and S. J. Gilbert, "Cognitive offloading," *Trends in Cognitive Sciences* 20(9), 2016. <https://doi.org/10.1016/j.tics.2016.07.002>
