# Document type: brainstorm (options, ideas, tool surveys)

An internal working page for thinking something through: what exists, how the pieces fit, which options there are and what each costs. The reader is the owner, later their team or an agent that picks the work up. It ends in a decision by the owner; the page prepares that decision and does not make it.

No kit, no installer, no banner. Default style: `field-notes`.

## Inventory and the confirmation gate

Collect facts read-only: the files, tools, documents or earlier discussion the topic rests on. Record each fact with its source in `.work/facts.md`, sorted into:

- **checked**: read in a source or seen in a run, with the path, URL or command;
- **proposal**: your idea, with the reason;
- **open**: nobody knows yet, with the one check that would settle it.

Settle cheap open points before the gate by running the check. In the gate message list the items by section, the options you will compare and their criteria. Skip the image question: this type has no banner. If the owner already approved the scope in the conversation, that is the answer; do not ask again.

## What the page holds

1. **Header**: the subject as a short title, and a lede of 1–3 sentences with the main finding first.
2. **Steps strip**: the proposed flow in 3–5 steps, with the exact commands where there are any. Leave `steps` empty when there is no flow.
3. **Comparison table** (`text.<lang>.compare`): 2–4 options as columns, criteria as rows. Use criteria that separate the options, always include the cost of each, and drop a row whose answers are all the same. Put a recommendation in `note` only if the owner wants one, with its reason.
4. **Cards**: one per item, option, risk or question.

## Cards for this type

- Groups are the topic's sections, in reading order.
- Kinds say what the item is: `skill`, `command`, `tool`, `idea`, `stage`, `option`, `decision`, `risk`, `question`. Use only the ones you need, at most eight.
- `desc`: what it is and why it matters here. `uses`: when to reach for it; for an option its criteria and cost; for a risk what happens and how to avoid it; for a question the check that would settle it.
- `how`: the exact command or setting, only if one exists.
- A proposal or an unchecked claim says so in its own text ("Proposal:", "Not checked:"), because a card is often read alone.
- `topicChips` suit a cross-cut, such as "used in the proposed flow".

## Review

No security gate, because nothing here is executable. Before publishing, compare every card marked as fact with `.work/facts.md`, and look for private data: internal pages quote real setups. When an open point is settled later, change its card and the affected table cell, then republish the same artifact.
