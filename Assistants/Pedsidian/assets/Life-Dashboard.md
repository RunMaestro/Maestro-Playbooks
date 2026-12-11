---
tags:
  - dashboard
---

# 🎛️ Life Dashboard

Computed by Dataview. Needs the Dataview plugin with JavaScript queries turned
on (Settings > Dataview > Enable JavaScript Queries). Edit the queries, not the
output.

## Overdue rituals

People whose ritual cap has passed, most overdue first. A ritual is declared in
a `People/` note's front matter (`RitualDinnerCap: 21`) and logged by a
`#RitualDinner` tag plus a link to the person in a `Journal/` entry.

```dataviewjs
const journal = dv.pages('"Journal"').where((page) => page.file.day);
const rows = [];
for (const person of dv.pages('"People"')) {
  for (const key of Object.keys(person)) {
    const match = key.match(/^Ritual(.+)Cap$/);
    if (!match) continue;
    const ritual = match[1];
    const cap = Number(person[key]);
    if (!Number.isFinite(cap) || cap <= 0) continue;
    const tag = `#ritual${ritual}`.toLowerCase();
    const days = journal
      .where((entry) => entry.file.tags.some((t) => t.toLowerCase() === tag))
      .where((entry) => entry.file.outlinks.some((link) => link.path === person.file.path))
      .map((entry) => entry.file.day)
      .sort((day) => day.toMillis(), 'desc');
    const last = days.length > 0 ? days[0] : null;
    const elapsed = last ? Math.floor((Date.now() - last.toMillis()) / 86400000) : null;
    const overdueBy = elapsed === null ? Infinity : elapsed - cap;
    if (overdueBy <= 0) continue;
    rows.push({
      person: person.file.link,
      ritual: person[`Ritual${ritual}Desc`] ?? ritual,
      cap,
      last: last ? last.toFormat('yyyy-MM-dd') : 'never',
      overdueBy,
    });
  }
}
rows.sort((a, b) => b.overdueBy - a.overdueBy);
if (rows.length === 0) {
  dv.paragraph('No overdue rituals.');
} else {
  dv.table(
    ['Person', 'Ritual', 'Every (days)', 'Last', 'Overdue by'],
    rows.map((row) => [
      row.person,
      row.ritual,
      row.cap,
      row.last,
      row.overdueBy === Infinity ? 'never done' : `${row.overdueBy} days`,
    ])
  );
}
```

## Open tasks

Every unchecked task outside the agent's folder, grouped by note.

```dataviewjs
const skip = ['__AGENT_FOLDER__/', 'Templates/'];
const tasks = dv
  .pages()
  .where((page) => !skip.some((folder) => page.file.path.startsWith(folder)))
  .file.tasks.where((task) => !task.completed);
if (tasks.length === 0) dv.paragraph('No open tasks.');
else dv.taskList(tasks.limit(50), true);
```

## Your last seven days

```dataview
TABLE WITHOUT ID file.link AS "Day", Summary
FROM "Journal"
WHERE file.day
SORT file.day DESC
LIMIT 7
```

## The agent's last seven days

```dataview
TABLE WITHOUT ID file.link AS "Day", Summary
FROM "__AGENT_FOLDER__/Journal"
WHERE file.day
SORT file.day DESC
LIMIT 7
```

## Reminders

![[__AGENT_FOLDER__/Reminders]]
