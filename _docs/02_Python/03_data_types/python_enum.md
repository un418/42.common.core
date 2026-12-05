# Enums in Python

An `Enum` is a **closed set of named constants**: each member has a name and a value, and nothing outside the set exists.

```python
from enum import Enum


class Rank(Enum):
    CADET = "cadet"
    OFFICER = "officer"
    CAPTAIN = "captain"
```

## Use cases

| Use case               | Example                          | What it brings                           |
|------------------------|----------------------------------|------------------------------------------|
| Fixed set of choices   | ranks, roles, colors             | a typo fails loudly instead of passing   |
| States                 | `PENDING`, `RUNNING`, `DONE`     | the possible states are listed in one place |
| Function parameter     | `move(Direction.NORTH)`          | clearer than a string or a boolean flag  |
| Validating input       | `Rank(user_input)`               | rejects unknown values with `ValueError` |
| Menus, exhaustive loop | `for rank in Rank:`              | adding a member updates every loop       |

**Not** for open or user-defined sets (names, cities): use `str`.

## Getting a member

| Syntax            | Looks up by | Result         | If missing       |
|-------------------|-------------|----------------|------------------|
| `Rank.CAPTAIN`    | attribute   | `Rank.CAPTAIN` | `AttributeError` |
| `Rank["CAPTAIN"]` | **name**    | `Rank.CAPTAIN` | `KeyError`       |
| `Rank("captain")` | **value**   | `Rank.CAPTAIN` | `ValueError`     |

## Reading a member

```python
rank = Rank.CAPTAIN

rank.name    # 'CAPTAIN'
rank.value   # 'captain'
```

## The whole set

```python
list(Rank)               # all members, in declaration order
[r.value for r in Rank]  # ['cadet', 'officer', 'captain']
len(Rank)                # 3
Rank.CAPTAIN in Rank     # True
```

## Comparing

| Expression                             | Result      | Why                       |
|----------------------------------------|-------------|---------------------------|
| `rank == Rank.CAPTAIN`                 | `True`      | same member               |
| `rank in (Rank.CAPTAIN, Rank.OFFICER)` | `True`      | one of several            |
| `rank == "captain"`                    | `False`     | a member is not its value |
| `rank.value == "captain"`              | `True`      | compares the strings      |
| `rank > Rank.CADET`                    | `TypeError` | a plain `Enum` has no order |

## Variants

| Class     | Difference                                                   |
|-----------|--------------------------------------------------------------|
| `Enum`    | default: members only equal themselves                       |
| `IntEnum` | members are also `int`: comparable and orderable             |
| `StrEnum` | members are also `str`: `member == "value"` is `True` (3.11+) |
| `Flag`    | members combine with <code>&#124;</code> and `&`                        |

`auto()` generates the values when they do not matter.
