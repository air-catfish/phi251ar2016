# RAG exam

Twelve exam-style questions asked with the local RAG stack after the index was
rebuilt for all 25 lectures (1,549 blocks). Retrieval is the top 6 cosine matches.
The model is `qwen3:8b` at temperature 0.2. Answers are verbatim. The sources are
the blocks the model received, not a separate fact check. No RAG MCP server is
configured; this uses `scripts/run-rag-exam.py`, which makes the same retrieval
and chat calls as `rag/ask.py`.

| # | Type | Question | Grade | Note |
| ---: | --- | --- | --- | --- |
| 1 | Short answer | What did Thales name as the arche, and what did Anaximander put in its place? | correct | Uses the L02 recap; L01 also covers it. |
| 2 | Short answer | State the Euthyphro dilemma and explain what it implies for divine command theory. | correct |  |
| 3 | Short answer | How does Plato's divided line order the four levels of knowledge? | correct |  |
| 4 | Short answer | List Aristotle's four causes and give one example of each. | correct |  |
| 5 | Short answer | What is Aristotle's doctrine of the mean? Use courage as the example. | correct |  |
| 6 | Short answer | What are the three kinds of friendship in Nicomachean Ethics VIII-IX? | correct |  |
| 7 | Short answer | How does Epicurus argue that death is nothing to fear? | correct |  |
| 8 | Short answer | What is the Stoic distinction between what is up to us and what is not? Use Epictetus. | correct |  |
| 9 | Short answer | What is Pyrrhonian epoché, and how does it aim at equanimity? | incorrect | Refused to answer; the L24 block was retrieved. |
| 10 | Essay | Compare Parmenides and Heraclitus on change. How does Plato try to move beyond their opposition? | correct |  |
| 11 | Essay | How do Plato and Aristotle differ on the nature of the soul? | correct |  |
| 12 | Essay | How does Plotinus derive the hierarchy of being from the One? | correct |  |

11 of 12 answers were correct. Question 9 is the only refusal. The L24 block was
retrieved, so this is a generation miss, not a retrieval gap.

Raw answers can be regenerated with `python scripts/run-rag-exam.py`. It writes
`rag/exam-raw.md`. The grades above are manual.

## 1. Short answer

**Question:** What did Thales name as the arche, and what did Anaximander put in its place?

**Answer:**

Thales named water as the arche [L02 00:04:52-00:05:48]. Anaximander named it apeiron [L02 00:04:52-00:05:48].

**Sources:**

- L02 00:03:36-00:04:51 (The Pre-Socratics: Xenophanes and Heraclitus)
- L01 00:19:36-00:20:54 (The Pre-Socratics: Milesians and Pythagoreans)
- L02 00:01:01-00:02:06 (The Pre-Socratics: Xenophanes and Heraclitus)
- L03 00:01:09-00:02:17 (The Eleatic Monists: Parmenides and Zeno)
- L02 00:04:52-00:05:48 (The Pre-Socratics: Xenophanes and Heraclitus)
- L02 00:10:36-00:11:37 (The Pre-Socratics: Xenophanes and Heraclitus)

## 2. Short answer

**Question:** State the Euthyphro dilemma and explain what it implies for divine command theory.

**Answer:**

The Euthyphro dilemma is the question of whether something is pious because the gods love it, or if the gods love it because it is pious. This is a fundamental question about the relationship between divine will and moral truth [L06 00:08:57-00:10:03]. 

This dilemma has significant implications for divine command theory, which posits that something is right or wrong solely because God says so [L05 01:11:13-01:12:16]. The dilemma challenges this theory by asking whether morality is derived from God's will or if God's will is based on moral truth. If morality is derived from God's will, then it raises the question of what makes God's will morally valid. Conversely, if God's will is based on moral truth, then morality is independent of God's will, which undermines the central claim of divine command theory [L06 00:11:30-00:12:36].

**Sources:**

- L06 00:12:39-00:14:21 (Plato's Euthyphro, Part II)
- L12 00:38:42-00:40:05 (Plato's Phaedo, Part II)
- L06 00:07:51-00:08:55 (Plato's Euthyphro, Part II)
- L06 00:11:30-00:12:36 (Plato's Euthyphro, Part II)
- L06 00:08:57-00:10:03 (Plato's Euthyphro, Part II)
- L05 01:11:13-01:12:16 (Plato's Euthyphro, Part I)

## 3. Short answer

**Question:** How does Plato's divided line order the four levels of knowledge?

**Answer:**

Plato's divided line orders the four levels of knowledge as follows: the first level is imagination, the second level is belief, the third level is reasoning, and the fourth level is understanding. These levels are structured in terms of how things are known, with the first two levels corresponding to the sensible world and the latter two levels corresponding to the intelligible world. The first level, imagination, involves images and sensory experiences, while the second level, belief, involves opinions based on sensory experiences. The third level, reasoning, involves logical deductions and mathematical reasoning, and the fourth level, understanding, involves knowledge of the Forms, which is the highest and most pure form of knowledge. This structure is discussed in the lecture [L13 00:53:24-00:55:17].

**Sources:**

- L25 00:23:24-00:24:31 (Plotinus and Neo-Platonism)
- L25 00:18:59-00:19:59 (Plotinus and Neo-Platonism)
- L25 00:38:39-00:39:35 (Plotinus and Neo-Platonism)
- L25 00:24:32-00:25:33 (Plotinus and Neo-Platonism)
- L13 00:53:24-00:55:17 (Plato's Republic, Books VI and VII)
- L14 00:34:34-00:35:48 (Plato's Parmenides)

## 4. Short answer

**Question:** List Aristotle's four causes and give one example of each.

**Answer:**

Aristotle's four causes are:

1. **Material Cause** - This refers to the material or substance from which something is made. Example: The material cause of a statue is the marble from which it is carved [L15 00:32:29-00:33:28].

2. **Formal Cause** - This is the form or design that gives a thing its structure and identity. Example: The formal cause of a statue is the shape or design that the sculptor intends to create [L16 00:10:32-00:11:30].

3. **Efficient Cause** - This is the source of the change or movement that brings something into existence. Example: The efficient cause of a statue is the sculptor who carves it [L15 01:04:22-01:05:14].

4. **Final Cause** - This is the purpose or end for which something exists. Example: The final cause of a statue is the purpose or function it serves, such as being a representation of a person [L15 01:03:05-01:04:20].

**Sources:**

- L25 00:36:51-00:37:43 (Plotinus and Neo-Platonism)
- L15 00:53:47-00:54:59 (Aristotle: Introduction, Physics II and Metaphysics I)
- L15 00:32:29-00:33:28 (Aristotle: Introduction, Physics II and Metaphysics I)
- L16 00:10:32-00:11:30 (Aristotle: On the Soul)
- L15 01:03:05-01:04:20 (Aristotle: Introduction, Physics II and Metaphysics I)
- L15 01:04:22-01:05:14 (Aristotle: Introduction, Physics II and Metaphysics I)

## 5. Short answer

**Question:** What is Aristotle's doctrine of the mean? Use courage as the example.

**Answer:**

Aristotle's doctrine of the mean is the idea that every virtue is a middle ground between two extremes, which are vices. Using courage as the example, the two vices are cowardice and recklessness or carelessness. Courage is the virtuous mean between these two extremes [L20 00:02:58-00:04:02].

**Sources:**

- L20 00:02:58-00:04:02 (Aristotle: Nicomachean Ethics, Books VIII and IX, Friendship)
- L18 00:00:03-00:01:39 (Aristotle: Nicomachean Ethics, Books II and III)
- L17 00:58:54-00:59:56 (Aristotle: Nicomachean Ethics, Books I and II)
- L10 01:09:39-01:10:57 (Plato's Republic II, Apology, and Crito)
- L18 00:38:42-00:39:44 (Aristotle: Nicomachean Ethics, Books II and III)
- L20 00:04:03-00:04:59 (Aristotle: Nicomachean Ethics, Books VIII and IX, Friendship)

## 6. Short answer

**Question:** What are the three kinds of friendship in Nicomachean Ethics VIII-IX?

**Answer:**

The three kinds of friendship in Nicomachean Ethics VIII-IX are defined based on the reasons why friends are friends. According to Aristotle, these three kinds are: (1) friendships based on utility, (2) friendships based on pleasure, and (3) friendships based on virtue [L20 00:26:38-00:27:39].

**Sources:**

- L20 00:14:39-00:15:30 (Aristotle: Nicomachean Ethics, Books VIII and IX, Friendship)
- L20 00:00:06-00:01:02 (Aristotle: Nicomachean Ethics, Books VIII and IX, Friendship)
- L20 00:26:38-00:27:39 (Aristotle: Nicomachean Ethics, Books VIII and IX, Friendship)
- L20 00:01:03-00:02:05 (Aristotle: Nicomachean Ethics, Books VIII and IX, Friendship)
- L20 00:31:22-00:32:22 (Aristotle: Nicomachean Ethics, Books VIII and IX, Friendship)
- L20 00:53:20-00:54:41 (Aristotle: Nicomachean Ethics, Books VIII and IX, Friendship)

## 7. Short answer

**Question:** How does Epicurus argue that death is nothing to fear?

**Answer:**

Epicurus argues that death is nothing to fear because, while you are alive, death is not present, and when death is present, you are not alive to experience it. Therefore, there is no experience of suffering during death, and thus no reason to fear it. He states that before you were born, you did not exist, and you should not be upset about that. Similarly, after death, you will not exist, so there is no reason to fear it. This argument is presented in his letter to Menoeceus and his Principal Doctrines [L21 00:56:53-00:58:06].

**Sources:**

- L21 00:56:53-00:58:06 (Epicurus)
- L21 00:59:03-01:00:06 (Epicurus)
- L22 00:23:39-00:24:40 (Stoicism: Epictetus's Enchiridion)
- L21 01:09:59-01:11:07 (Epicurus)
- L23 01:07:00-01:08:13 (Stoicism: Marcus Aurelius's Meditations)
- L21 01:11:14-01:12:41 (Epicurus)

## 8. Short answer

**Question:** What is the Stoic distinction between what is up to us and what is not? Use Epictetus.

**Answer:**

The Stoic distinction between what is up to us and what is not, as discussed in relation to Epictetus, is that we have control over our own mind, our will, and our desires, while external events and circumstances are beyond our control [L22 00:11:51-00:12:57]. Epictetus emphasizes that virtue lies in aligning our will and desires with nature, focusing on what we can shape internally rather than external conditions [L22 00:11:51-00:12:57]. This idea is rooted in the Stoic belief that true freedom comes from mastering one's internal responses rather than external circumstances [L22 00:14:06-00:15:10].

**Sources:**

- L22 00:24:42-00:25:52 (Stoicism: Epictetus's Enchiridion)
- L22 00:00:03-00:01:17 (Stoicism: Epictetus's Enchiridion)
- L21 01:12:43-01:13:45 (Epicurus)
- L22 00:10:29-00:11:49 (Stoicism: Epictetus's Enchiridion)
- L22 00:11:51-00:12:57 (Stoicism: Epictetus's Enchiridion)
- L22 00:14:06-00:15:10 (Stoicism: Epictetus's Enchiridion)

## 9. Short answer

**Question:** What is Pyrrhonian epoché, and how does it aim at equanimity?

**Answer:**

The provided excerpts do not contain information about Pyrrhonian epoché or how it aims at equanimity.

**Sources:**

- L21 01:09:59-01:11:07 (Epicurus)
- L21 01:11:14-01:12:41 (Epicurus)
- L24 00:53:31-00:54:32 (Pyrrhonic Skepticism)
- L21 01:08:44-01:09:59 (Epicurus)
- L21 00:51:55-00:53:10 (Epicurus)
- L21 01:12:43-01:13:45 (Epicurus)

## 10. Essay

**Question:** Compare Parmenides and Heraclitus on change. How does Plato try to move beyond their opposition?

**Answer:**

Parmenides and Heraclitus hold fundamentally opposing views on change. Heraclitus asserts that everything is in a constant state of change, and he denies the existence of a unified "you" over time, as any "you" is only momentary due to constant transformation. In contrast, Parmenides denies the possibility of change altogether, arguing that there is no separation between you and anything else; there is only being, which is unchanging and indivisible. This view is sometimes likened to Eastern philosophies, such as Buddhism, which also suggest that the perception of separation is an illusion [L03 00:56:13-00:57:20].

Plato attempts to move beyond this opposition by proposing a theory of forms. He seeks a third path that lies between the Eleatic view of a single, unchanging reality and the Heraclitean view of constant flux. Plato's theory suggests there is a substance underlying change that holds things together over time, allowing for both unity and multiplicity. This substance is not the same as the unchanging "one" of Parmenides, nor is it the ever-changing flux of Heraclitus. Instead, it represents an attempt to reconcile the two perspectives by positing a realm of forms that provides a stable foundation for the changing world we experience [L14 00:15:30-00:16:29].

**Sources:**

- L03 00:56:13-00:57:20 (The Eleatic Monists: Parmenides and Zeno)
- L04 01:00:53-01:02:09 (The Pluralists and the Sophists)
- L02 01:11:16-01:12:21 (The Pre-Socratics: Xenophanes and Heraclitus)
- L14 00:15:30-00:16:29 (Plato's Parmenides)
- L02 00:51:47-00:52:57 (The Pre-Socratics: Xenophanes and Heraclitus)
- L02 00:31:29-00:32:46 (The Pre-Socratics: Xenophanes and Heraclitus)

## 11. Essay

**Question:** How do Plato and Aristotle differ on the nature of the soul?

**Answer:**

Plato and Aristotle differ significantly on the nature of the soul. According to Plato, the soul is identified with form, which is separated from matter, both in terms of thinking and being. This separation leads to the concept of an immortal soul that exists independently of the body [L16 00:12:54-00:14:14]. In contrast, Aristotle does not view the soul in the same way. He suggests that the soul is not simply form, and it is not necessarily separated from the body. The soul, according to Aristotle, is the form of a living body, and it is not immortal in the same sense as Plato's soul. For example, Aristotle uses the analogy of a statue of a horse, which has the form of a horse but is not a living being, to illustrate that the soul is the form of a living body, not just any form [L16 00:12:54-00:14:14].

**Sources:**

- L15 00:11:26-00:12:24 (Aristotle: Introduction, Physics II and Metaphysics I)
- L12 00:47:05-00:48:41 (Plato's Phaedo, Part II)
- L16 00:12:54-00:14:14 (Aristotle: On the Soul)
- L25 00:28:36-00:29:45 (Plotinus and Neo-Platonism)
- L15 01:11:57-01:12:24 (Aristotle: Introduction, Physics II and Metaphysics I)
- L14 00:54:50-00:56:05 (Plato's Parmenides)

## 12. Essay

**Question:** How does Plotinus derive the hierarchy of being from the One?

**Answer:**

Plotinus derives the hierarchy of being from the One through a process of emanation, where the One is the ultimate source and the highest level of being, which is beyond being in the conventional sense. The One is the first and ultimate principle, and from it, the intellect and soul emanate. The intellect is the second principle, which is the first level of being that can be understood, and it is the source of all intelligible forms. The soul is the third principle, which is the first level of being that can be experienced. The hierarchy is characterized by a flow of being from the One down through the intellect and soul to matter, with each level being an image of the next. This process is described as a kind of virtuality, where the One is virtually many and can be divided into smaller things, with the intellect and soul being the first levels of this division. [L25 00:33:16-00:34:26]

**Sources:**

- L25 00:38:39-00:39:35 (Plotinus and Neo-Platonism)
- L25 00:32:09-00:33:12 (Plotinus and Neo-Platonism)
- L25 00:17:27-00:18:57 (Plotinus and Neo-Platonism)
- L25 00:33:16-00:34:26 (Plotinus and Neo-Platonism)
- L14 00:15:30-00:16:29 (Plato's Parmenides)
- L25 00:53:08-00:54:05 (Plotinus and Neo-Platonism)
