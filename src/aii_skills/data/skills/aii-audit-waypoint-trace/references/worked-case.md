# Does a terminal label establish an ordered trace?

This single-step fixture requires one observation and one action with
the IDs below. The third field links an action to a prior observation.
The terminal event must be last and match the declared target.

```pycon
>>> cue = ("observation", "cue-1", None)
>>> move = ("action", "move-1", "cue-1")
>>> done = ("terminal", "arrival", None)
>>> required = {cue[:2], move[:2]}
>>> def check(events):
...     seen = set()
...     for index, (kind, ident, parent) in enumerate(events):
...         key = kind, ident
...         if kind == "terminal":
...             if (kind, ident, parent) != done or index != len(events) - 1:
...                 return "invalid terminal"
...             return "complete" if seen == required else "missing record"
...         if key not in required:
...             return "unexpected record"
...         if key in seen:
...             return "duplicate record"
...         if kind == "observation" and parent is not None:
...             return "invalid observation"
...         if kind == "action" and ("observation", parent) not in seen:
...             return "unbound action"
...         seen.add(key)
...     return "missing terminal"
>>> check([cue, move, done])
'complete'
>>> check([move, cue, done]), check([cue, done, move])
('unbound action', 'invalid terminal')
>>> check([done]), check([cue, done]), check([cue, move])
('missing record', 'missing record', 'missing terminal')
>>> check([cue, cue, move, done]), check([cue, move, move, done])
('duplicate record', 'duplicate record')
>>> check([cue, ("action", "move-1", "cue-2"), done])
'unbound action'
>>> check([cue, move, ("terminal", "timeout", None)])
'invalid terminal'

```

This test checks event lineage against a declared roster. A different
fixture can allow multiple actions per observation. Use that fixture's
own event IDs, transitions and stopping rule before reporting success.

This is an original, synthetic exercise. The [pinned public entry point](https://github.com/ActiveInferenceInstitute/active_fractal_rabbit/blob/66e7c42704c4edeccf9be2eac1ce1bc0bc029aa2/docs/guides/quickstart.md) supplies project context for the method. Execute a native path separately if a claim depends on that path.
