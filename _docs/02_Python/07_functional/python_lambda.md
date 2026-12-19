# Lambda

![lambda vs def](../../_assets/python_lambda_vs_def_en.png)

## What it is

|                        | `lambda`                          | `def`                      |
| ---------------------- | --------------------------------- | -------------------------- |
| Is a                   | **expression**                    | **statement**              |
| Name                   | none (`<lambda>` in tracebacks)   | the name you bind          |
| Body                   | one expression, implicit `return` | any block of statements    |
| Docstring / type hints | no                                | yes                        |
| Result                 | a `function` object               | the same `function` object |

`lambda` is not a different kind of function: it is a **shortcut to build an anonymous function object where an expression is expected**.

```python
type(lambda: 0)  # <class 'function'>  — same type as a def function
```

## Where it shines

Functions that take a function (*higher-order*) accept **any callable**: a lambda is just the shortest way to write a throwaway one, right where it is used.

```python
sorted(items, key=lambda a: a["power"], reverse=True)   # sort key
list(filter(lambda m: m["power"] >= 70, mages))         # keep if True
list(map(lambda s: f"* {s} *", spells))                 # transform each
max(mages, key=lambda m: m["power"])                    # compare by a field
```

A lambda is not mandatory: a callable that already exists works as well.

```python
sorted(words, key=len)
list(map(str.upper, words))
```

## Do not name a lambda

Naming a lambda turns it into a reusable function, and the convention (PEP 8) is then a `def`. flake8 enforces it as **E731**.

```python
power = lambda a: a["power"]        # E731: do not assign a lambda expression, use a def

def power(a: dict) -> int:          # a name is needed -> write a def
    return a["power"]
```

## Same lambda repeated?

Writing `lambda m: m["power"]` several times is the signal to step back. Naming the lambda is not the way out. Instead:

- **compute the extracted values once** in an ordinary variable, then reuse it;
- or **use a `def`** if the logic is really shared.

## Lambda or `def`?

| Situation                                                      | Pick                              |
| -------------------------------------------------------------- | --------------------------------- |
| One short expression, used once, as an argument                | `lambda`                          |
| Several lines, or needs `if`/`try`/loops as statements         | `def`                             |
| Used in several places                                         | `def` (or compute the value once) |
| Needs a docstring, type hints or a readable traceback          | `def`                             |
| An existing callable already does the job (`len`, `str.upper`) | no lambda at all                  |

## Gotcha — late binding

A lambda looks its variables up **when it is called**, not when it is created.

```python
fs = [lambda: i for i in range(3)]
[f() for f in fs]                   # [2, 2, 2]  — every lambda sees the final i

fs = [lambda i=i: i for i in range(3)]
[f() for f in fs]                   # [0, 1, 2]  — default argument freezes the value
```

^d3b11d

## Defense one-liner

> [!NOTE]
> A lambda is an anonymous, single-expression function written where it is used. Use it for short throwaway callables passed to `sorted`, `map`, `filter`, `min`, `max`. As soon as it needs a name, several lines, a docstring or type hints, write a `def`.

[Lambda or `def`?](#Lambda%20or%20`def`?)