# Python Module 09 — Concepts Guide (Pydantic Models & Validation)

> Subject: *Cosmic Data — Discover Pydantic Models & Validation* (`_subjects/M2/en.python_mod09.v3.0.subject.pdf`, v3.0). Python ≥ 3.10, flake8 + mypy clean, **comprehensive** type annotations, "exception handling should protect the data streams from corruption". **Pydantic 2.x, installed with pip, inside a virtual environment** — mandatory for every exercise. Authorized per exercise: **None** beyond Pydantic; the preamble adds all built-ins, all standard classes with their methods, and the standard library (`json`, `csv`, `datetime`, … — so `enum` and `typing` too). The v1 API is explicitly ruled out: *"Avoid deprecated decorators like @validator."*

> Every behaviour quoted in this guide was checked on **Pydantic 2.14.4 / Python 3.10** (the project venv), and on **Python 3.15** for the version-sensitive points.

---

## 0. The big picture — "type hints that bite"

Up to P08, annotations were promises checked by mypy and **ignored at runtime**: `x: int = "hello"` runs without a complaint. Pydantic turns those same annotations into a runtime parser. The class body *is* the schema, constructing an instance *is* the validation, and the outcome is binary: a fully typed object, or a `ValidationError` and **no object at all**.

| Ex  | Layer                               | Question it answers                                     | Pydantic tool                            |
| --- | ----------------------------------- | ------------------------------------------------------- | ---------------------------------------- |
| ex0 | **Field-level** validation          | Is each value, on its own, the right type and in range? | `BaseModel`, `Field(...)` constraints    |
| ex1 | **Model-level** (cross-field) rules | Do the values make sense *together*?                    | `@model_validator(mode="after")`, `Enum` |
| ex2 | **Structural** validation           | Is every object *inside* the object valid too?          | nested models, `list[Model]`             |

### The one image: what happens when you call `Model(**data)`

```
  raw input  (dict from JSON / CSV / kwargs)
        │
        ▼
  ┌──────────────────────────────────┐
  │ 1. mode="before" validators      │  raw data, may reshape it        (not needed here)
  ├──────────────────────────────────┤
  │ 2. per field, independently:     │
  │      coerce  ──▶  constrain      │  "6" → 6, then 1 ≤ 6 ≤ 20          (ex0)
  │      nested model? → recurse     │  each crew dict → a member model   (ex2)
  │      then @field_validator(s)    │  one field at a time             (not needed here)
  ├──────────────────────────────────┤  ── any field failed? ──▶ ValidationError
  │ 3. mode="after" validators       │  sees a fully built, typed `self`  (ex1, ex2)
  └──────────────────────────────────┘  ── raised? ───────────▶ ValidationError
        │
        ▼
  a valid instance  —  or no instance at all
```

Two facts in this picture answer most defense questions:

1. **Field errors are collected.** Two bad fields → one `ValidationError` carrying two errors, not a stop at the first.
2. **Step 3 never runs if step 2 failed.** An after-validator can trust every attribute of `self` — and is silent when a field is already broken.

And there is a **step 0** the picture doesn't show: the `class` statement itself. When the class body executes, Pydantic collects the annotations and compiles them into a validator (`Model.__pydantic_validator__`, a `SchemaValidator`) — **once, at import**. Constructing an instance only *runs* it.

### Where a rule belongs — one line sorts every requirement

**A rule about one value goes in `Field`. A rule that needs two values goes in a model validator.** `station_id: 3-10 characters` is a `Field`; *"physical contact reports must be verified"* needs `contact_type` **and** `is_verified`, so it is a model validator. Every requirement of the three exercises falls on one side of that line — the one worth discussing is the "AC" prefix rule (§2).

### Why not hand-written `if`s?

| Hand-written checks                                 | Pydantic model                                                                 |
| --------------------------------------------------- | ------------------------------------------------------------------------------ |
| scattered over every function that touches the data | declared once, in the class body                                               |
| stop at the first failure                           | every field error collected in one exception                                   |
| no machine-readable description                     | `model_json_schema()` for free                                                 |
| Python `if`s, re-run by you                         | compiled once, at class creation, into `pydantic-core` (Rust)                  |
| a "validated" dict is still a dict                  | a validated object **is** its type — downstream code has nothing left to check |

### What the module is actually teaching: validate at the boundary

Data from outside (a JSON file, an API, a CSV) is untrusted. Validate it **once, where it enters**, turn it into a typed object, and the rest of the program never re-checks it. The slogan is *"parse, don't validate"*: the output of validation is a **better type**, not a boolean. That is the honest reading of "exception handling should protect the data streams from corruption" — an invalid record must never become an object that travels further.

> **Pro Tip** (subject, intro): *"Pydantic automatically converts compatible types (like strings to datetime) and provides detailed error messages when validation fails. This makes it perfect for building robust APIs and data processing systems!"*

---

## 1. Ex0 — BASEMODEL & FIELD CONSTRAINTS

### The concept

Inherit from `BaseModel`, annotate class attributes. The **annotation** is the type; `Field(...)` adds **constraints, a default, and metadata**. Pydantic generates `__init__`, `__repr__`, `__eq__`, `model_dump()`, a JSON schema — you write none of them.

```python
from datetime import datetime
from pydantic import BaseModel, Field


class Probe(BaseModel):
    code: str = Field(min_length=2, max_length=8)
    fuel: float = Field(ge=0.0, le=100.0)
    launched: datetime
    active: bool = True


Probe.model_validate({"code": "VG1", "fuel": "42.5", "launched": "2024-01-15T10:30:00"})
# Probe(code='VG1', fuel=42.5, launched=datetime(2024, 1, 15, 10, 30), active=True)
```

### `@dataclass` vs `BaseModel` — the comparison to have ready

|                         | `@dataclass`                           | `BaseModel`                                        |
| ----------------------- | -------------------------------------- | -------------------------------------------------- |
| generated `__init__`    | ✅                                      | ✅                                                  |
| checks types at runtime | ❌ annotations are ignored              | ✅ coerces, then validates                          |
| ranges / lengths        | ❌ hand-written in `__post_init__`      | ✅ declared in `Field(...)`                         |
| nested dicts → objects  | ❌                                      | ✅ recursive                                        |
| error report            | whatever you raise, first failure only | structured `ValidationError`, all field errors     |
| serialization           | `dataclasses.asdict()`                 | `model_dump()` / `model_dump_json()`               |
| cost                    | stdlib                                 | third-party, compiled core (`pydantic-core`, Rust) |

### `Field` — the constraint vocabulary

| Keyword                     | Applies to | Meaning                                           | Error `type` when broken                 |
| --------------------------- | ---------- | ------------------------------------------------- | ---------------------------------------- |
| `min_length` / `max_length` | `str`      | length bounds, **inclusive**                      | `string_too_short` / `string_too_long`   |
| `min_length` / `max_length` | `list`     | number of items, inclusive                        | `too_short` / `too_long`                 |
| `ge` / `le`                 | numbers    | ≥ / ≤ — **inclusive**                             | `greater_than_equal` / `less_than_equal` |
| `gt` / `lt`                 | numbers    | > / < — exclusive                                 | `greater_than` / `less_than`             |
| `pattern`                   | `str`      | regex the string must match                       | `string_pattern_mismatch`                |
| `default=...`               | any        | value used when the key is absent                 | —                                        |
| `description=...`           | any        | documentation, ends up in `model_json_schema()`   | —                                        |
| `default_factory=...`       | any        | a callable producing the default (`datetime.now`) | —                                        |
| `strict=True`               | any        | no coercion for this field only                   | `int_type`, `string_type`…               |

Defense reflex: *"1-20 people"* and *"0.0-100.0 percent"* are **closed** intervals — inclusive or exclusive is a choice you should be able to justify from the wording, not from habit. Float bounds are **exact comparisons**: `100.00000000000001` fails `le=100.0`, and so do `nan` and `inf` — don't chase that with rounding.

Mutable defaults: `@dataclass` refuses `xs: list = []`; Pydantic **copies** the default for each instance, so `xs: list[int] = []` is safe there. `default_factory` is for defaults that must be *computed* at construction time.

### Two spellings for the same constraints

```python
from typing import Annotated

StationCode = Annotated[str, Field(min_length=3, max_length=10)]   # type + rules, reusable


class Probe(BaseModel):
    code: str = Field(min_length=3, max_length=10)    # classic: rules attached to this field
    backup_code: StationCode                          # Annotated: rules travel with the type
```

Both validate identically and both pass mypy. `Annotated` is what the v2 docs lean toward: the type and its constraints become one reusable name. Pick one, stay consistent, and be able to say why.

### Required vs optional — the v2 rule everyone gets wrong

| Declaration               | Must be passed? | Accepts `None`? |
| ------------------------- | --------------- | --------------- |
| `x: str`                  | yes             | no              |
| `x: Optional[str]`        | **yes** (v2!)   | yes             |
| `x: Optional[str] = None` | no              | yes             |
| `x: str = "n/a"`          | no              | no              |

`Optional` means **"may be None"**, not **"may be omitted"** — only a *default* makes a field omittable. Omitting the second form gives `Field required` (type `missing`). Pydantic v1 added the `None` default silently; v2 does not. On 3.10 the `str | None` spelling is equivalent to `Optional[str]`. A length constraint on an optional field is only checked when a string is actually given — `None` passes it.

### Lax mode: what converts and what doesn't — the ex0 *Think About*

> **Think About** (subject, ex0): *"How does Pydantic's automatic type conversion work? What happens when you pass a string timestamp to a datetime field?"*

| Field type | Input                       | Result                                               |
| ---------- | --------------------------- | ---------------------------------------------------- |
| `int`      | `"6"`                       | ✅ `6`                                                |
| `int`      | `6.0`                       | ✅ `6`                                                |
| `int`      | `6.5`                       | ❌ `int_from_float` — never silently truncated        |
| `int`      | `True`                      | ✅ `1` — `bool` is a subclass of `int`                |
| `float`    | `2500`                      | ✅ `2500.0` (a real `float`)                          |
| `str`      | `123`                       | ❌ `string_type` — numbers are **not** stringified    |
| `bool`     | `"yes"` / `"true"` / `1`    | ✅ `True`                                             |
| `bool`     | `"False"` / `"off"` / `"0"` | ✅ `False`                                            |
| `bool`     | `"maybe"` / `""` / `2`      | ❌ `bool_parsing`                                     |
| `datetime` | `"2024-01-15T10:30:00"`     | ✅ naive `datetime(2024, 1, 15, 10, 30)`              |
| `datetime` | `"2024-01-15"`              | ✅ naive, midnight                                    |
| `datetime` | `1700000000`                | ✅ Unix timestamp → **UTC-aware** datetime            |
| `datetime` | `"15/01/2024"`              | ❌ `datetime_from_date_parsing` — ISO 8601 only       |
| `Enum`     | `"radio"` / `"RADIO"`       | ✅ member / ❌ `enum` — matched on the **exact value** |

**The rule behind the table:** Pydantic converts when the conversion **loses nothing and means one thing**; it refuses otherwise (`6.5` → `int` would lose `.5`); a string is parsed only if it is in an **accepted format** — for datetimes, ISO 8601 / RFC 3339, so `15/01/2024` is rejected as a format, not guessed at. This is *lax mode*, the default. **Strict mode** switches it off at three scopes — `Field(strict=True)` for one field, `model_config = ConfigDict(strict=True)` for the model, or the `StrictInt` / `StrictStr` types — and `"5"` → `int` then fails with `int_type`. Having an opinion on which mode suits data arriving from a CSV (where *everything* is a string) completes the answer.

**`bool` is not truthiness.** In plain Python `bool("False")` is `True` — any non-empty string is. Pydantic *parses* a fixed vocabulary (`"false"`, `"off"`, `"0"`, `"no"`…) and rejects everything else, including `""` and `2`. That is the difference between a cast and a parse.

Side note on datetimes: naive and aware values can't be compared (`TypeError`). The provided data is all naive ISO strings — mixing in a Unix timestamp would make it aware. The `AwareDatetime` / `NaiveDatetime` types let a field demand one or the other (`timezone_aware` error on a naive string).

### `ValidationError` — anatomy

```
1 validation error for Probe
fuel                                                         ← loc
  Input should be less than or equal to 100 [type=less_than_equal, input_value=200, input_type=int]
    For further information visit https://errors.pydantic.dev/2.14/v/less_than_equal
```

| API               | Gives                                                           |
| ----------------- | --------------------------------------------------------------- |
| `str(e)`          | the full multi-line report above                                |
| `e.errors()`      | a list of dicts: `type`, `loc`, `msg`, `input`, `ctx` (+ `url`) |
| `e.error_count()` | how many errors                                                 |
| `e.title`         | the name of the model that was being built                      |

The ex0 expected line *"Input should be less than or equal to 20"* is **one error's `msg`**, not `str(e)`. What you print when there are several errors is your call — have an answer ready.

`ValidationError` **is a subclass of `ValueError`**: `except ValueError` catches it — along with every unrelated `ValueError`. Catch the narrowest thing that expresses what you expect.

### What is *not* validated by default

| Situation                                | Default behaviour                          | Switch                                 |
| ---------------------------------------- | ------------------------------------------ | -------------------------------------- |
| `obj.crew = 99` after construction       | accepted, **no** re-validation             | `ConfigDict(validate_assignment=True)` |
| unknown key in the input                 | silently dropped                           | `ConfigDict(extra="forbid")`           |
| an already-built model passed as a field | reused as-is, same object, not re-checked  | `revalidate_instances` (config)        |
| a default that breaks its own constraint | accepted: `Field(default=-5, ge=0)` builds | `ConfigDict(validate_default=True)`    |

None of these are required by the subject — but "a validated object can become invalid later" is exactly the kind of question that separates *using* Pydantic from *understanding* it. The first and third rows are the same fact seen from two sides: validation happens **at construction**, and a member mutated after it was built won't be caught by the parent either.

### `model_config` — the knobs worth knowing

| Setting                     | Effect                                        | Why you'd want it here                                     |
| --------------------------- | --------------------------------------------- | ---------------------------------------------------------- |
| `extra="forbid"`            | unknown keys raise instead of vanishing       | a misspelled key in the input data stops being silent      |
| `frozen=True`               | assignment raises `frozen_instance`; hashable | a validated record can't drift                             |
| `validate_assignment=True`  | re-validate on every attribute set            | closes the mutation hole, keeps the object mutable         |
| `validate_default=True`     | defaults go through their own constraints     | catches a default that contradicts its `Field`             |
| `str_strip_whitespace=True` | trims strings *before* length checks          | CSV hygiene: `"  ab  "` then fails `min_length=3`          |
| `use_enum_values=True`      | stores the raw value, not the member          | the printing trap of §2 — with a typing cost, see there    |
| `strict=True`               | no coercion anywhere in the model             | when the source is already typed (JSON from your own code) |

### mypy vs the runtime — they disagree, on purpose

Pydantic v2 declares `BaseModel` with `@dataclass_transform` (PEP 681), so plain mypy checks a constructor call like a dataclass call:

```python
Probe(code="VG1", fuel="42.5", launched="2024-01-15T10:30:00")
# runtime: fine, coerced          mypy: error [arg-type] ×2

data: dict[str, Any] = json.load(f)
Probe(**data)                     # mypy: fine — values are Any
Probe.model_validate(data)        # mypy: fine — this API takes raw input by design
```

The subject requires mypy-clean code *and* asks you to demonstrate coercion. Both are possible; how you reconcile them is part of the design. Pydantic also ships an optional mypy plugin — not required here.

---

## 2. Ex1 — MODEL_VALIDATOR & ENUM

### The concept

A `Field` constraint sees **one value**. A business rule like *"telepathic contact requires at least 3 witnesses"* relates **several fields** — no single field can check it. That is the job of a **model validator** in `"after"` mode: it runs once every field is valid, receives the finished instance as `self`, and either raises or **returns `self`**.

```python
from datetime import datetime
from pydantic import BaseModel, model_validator


class Booking(BaseModel):
    check_in: datetime
    check_out: datetime

    @model_validator(mode="after")
    def check_dates(self) -> "Booking":
        if self.check_out <= self.check_in:
            raise ValueError("check_out must be after check_in")
        return self
```

The return annotation is a string because the class isn't finished when the method is defined. `typing.Self` would be the modern spelling — **3.11+**, and the project venv is 3.10.

> **Important** (subject, General Instructions): *"This activity focuses on Pydantic v2 syntax. Avoid deprecated decorators like @validator - use @model_validator for custom validation instead."*

> **Advanced Tip** (subject, ex1): *"The @model_validator decorator allows you to validate the entire model after all fields have been validated. Remember to return self at the end of your validator function."*

### The validator families

| Decorator                         | Receives                     | Shape                              | For                                                       |
| --------------------------------- | ---------------------------- | ---------------------------------- | --------------------------------------------------------- |
| `@field_validator("x")`           | one field's value            | classmethod `(cls, v) -> v`        | a one-field rule `Field()` can't express                  |
| `@model_validator(mode="before")` | the raw input (often a dict) | classmethod `(cls, data) -> data`  | reshaping input before fields are parsed                  |
| `@model_validator(mode="after")`  | the built instance           | method `(self) -> self`            | **cross-field rules — this module**                       |
| `@model_validator(mode="wrap")`   | raw input + a `handler`      | classmethod `(cls, data, handler)` | code on both sides of the inner validation; rarely needed |
| `@validator` / `@root_validator`  | —                            | Pydantic v1                        | ❌ emits `PydanticDeprecatedSince20`                       |

### What a raise inside the validator turns into

| Inside the validator    | Becomes                                     | `msg`                   | `loc`              |
| ----------------------- | ------------------------------------------- | ----------------------- | ------------------ |
| `raise ValueError("X")` | `ValidationError`, `type=value_error`       | `"Value error, X"`      | `()` — whole model |
| `assert cond, "X"`      | `ValidationError`, `type=assertion_error`   | `"Assertion failed, X"` | `()`               |
| `raise TypeError("X")`  | **not converted** — the `TypeError` escapes | —                       | —                  |
| forgot `return self`    | `UserWarning`, instance still created       | —                       | —                  |

Three consequences worth saying out loud:

- The ex1 expected line *"Telepathic contact requires at least 3 witnesses"* has **no** `Value error, ` prefix — `msg` has one. The original exception object is kept in the error dict's `ctx`. Getting from one to the other is yours to design.
- `assert` disappears under `python -O`: the rule silently stops existing. Raise, don't assert (Effective Python, Item 81).
- `loc` is empty: nothing tells the reader which field is at fault, so the **message** has to name the rule.

### One raise, one message

A validator stops at its first `raise`. The provided `invalid_contacts.json` opens with a record breaking **two** rules (an ID without `AC` *and* a strong signal with no message): only one is reported, and which one depends on the order of your checks. First-failure is simple and matches the subject's single-line expected output; collecting every broken rule and raising once is richer. Both are defensible — know which one you chose and why.

**Splitting the rules into several `@model_validator` methods does not change this.** They run in definition order, and the first one that raises stops the rest: two validators that both raise still produce **one** error. Several small validators read like the specification and are easier to extend live during a review — but collecting every broken rule is a deliberate design on your side, not something splitting gives you for free.

### The "AC" rule — three places it could live

*"Contact ID must start with 'AC'"* only needs `contact_id`: by §0's rule it is a **single-field** rule that the subject places in the model validator. It could live in three places, and what the user sees changes with each:

| Where                            | Error `type`              | `loc`             | `msg`                               |
| -------------------------------- | ------------------------- | ----------------- | ----------------------------------- |
| `Field(pattern=r"^AC")`          | `string_pattern_mismatch` | `('contact_id',)` | `String should match pattern '^AC'` |
| `@field_validator("contact_id")` | `value_error`             | `('contact_id',)` | `Value error, <your message>`       |
| `@model_validator(mode="after")` | `value_error`             | `()`              | `Value error, <your message>`       |

The more local the rule, the more precise the `loc`. Implement what the subject asks, and say at defense that you noticed — being able to rank the three is worth more than the placement itself.

### Enum — values, members, and a version trap

Pydantic matches an incoming string against the enum's **values**, exactly (`"radio"` ✅, `"RADIO"` ❌). The field then holds a **member**, not a string — and how that member prints depends on the base class *and* on the Python version:

| Base class     | `member == "radio"` | `f"{member}"` on 3.10 | `f"{member}"` on 3.11+ | Exists on 3.10 |
| -------------- | ------------------- | --------------------- | ---------------------- | -------------- |
| `Enum`         | `False`             | `'C.RADIO'`           | `'C.RADIO'`            | ✅              |
| `(str, Enum)`  | `True`              | `'radio'`             | **`'C.RADIO'`**        | ✅              |
| `StrEnum`      | `True`              | —                     | `'radio'`              | ❌ (3.11+)      |
| any — `.value` | —                   | `'radio'`             | `'radio'`              | ✅              |

Python 3.11 changed `Enum.__format__()` to match `__str__()` (What's New in 3.11). The expected outputs print `Type: radio` and `(commander)`; the subject allows "3.10 **or later**", so code that looks right in the 3.10 venv can print `ContactType.RADIO` on the reviewer's machine. `ConfigDict(use_enum_values=True)` is another lever: the field then stores the plain value instead of the member — **at a price**. The annotation still says `ContactType`, so mypy accepts `obj.contact_type.value`… which crashes at runtime with `AttributeError: 'str' object has no attribute 'value'`. mypy and the runtime now disagree about the type: printing `.value` explicitly keeps the type where it belongs.

### Requirement → kind of check

| Rule                                          | Fields involved                       | Kind of check                     | Note                                                              |
| --------------------------------------------- | ------------------------------------- | --------------------------------- | ----------------------------------------------------------------- |
| Contact ID must start with "AC"               | `contact_id`                          | string prefix                     | a single-field rule the subject places here — see above           |
| Physical contact must be verified             | `contact_type`, `is_verified`         | implication: type ⇒ flag          | compare against the **member**, not a raw string                  |
| Telepathic needs at least 3 witnesses         | `contact_type`, `witness_count`       | implication: type ⇒ threshold     | "at least" = ≥                                                    |
| Strong signals (> 7.0) should include message | `signal_strength`, `message_received` | implication: threshold ⇒ presence | strict >; what counts as "included" (`None`? `""`?) is a decision |

An implication *A ⇒ B* is broken **only** when A is true and B is false. Every rule of ex1 and ex2 has that shape — say it once, and the four checks stop looking like four special cases.

Interpretation points to settle before the defense:

- The fourth rule says **should**, the others say **must**. Rejecting is the natural reading in a validator, but it is a reading.
- The provided generator writes a message only for signals > 6.0, and then only 70 % of the time — so some generated contacts above 7.0 have none, and **your validator will reject them**. That's expected: the generator never promised valid data.

---

## 3. Ex2 — NESTED MODELS

### The concept

A model can be the **type of a field**. `crew: list[Member]` tells Pydantic to validate the list, then each element *as a `Member`*: dicts become instances, recursively, each running its own full pipeline. Constraints split cleanly in two levels:

```python
class Ship(BaseModel):
    name: str = Field(min_length=2)
    crew: int = Field(ge=1)


class Fleet(BaseModel):
    ships: list[Ship] = Field(min_length=1, max_length=5)   # ← on the container


Fleet.model_validate({"ships": [{"name": "Nova", "crew": 3}, {"name": "X", "crew": 0}]})
# 2 errors:  loc ('ships', 1, 'name') string_too_short
#            loc ('ships', 1, 'crew') greater_than_equal
```

`min_length` / `max_length` on a `list` count **items** (`too_short` / `too_long`), not characters. `list[...]` works as an annotation since 3.9 — `typing.List` is unnecessary.

### Answering the ex2 *Think About*

> **Think About** (subject, ex2): *"How does Pydantic handle validation of nested models? What happens when a CrewMember fails validation within a SpaceMission?"*

| Question                                  | Answer (verified)                                                                                                         |
| ----------------------------------------- | ------------------------------------------------------------------------------------------------------------------------- |
| How are nested models validated?          | depth-first: each element runs its own model's whole pipeline (coerce, constrain, its own validators) inside the parent's |
| What if one member fails?                 | the **whole mission** fails — one `ValidationError` titled with the parent, `loc` a path like `('crew', 1, 'age')`        |
| Does the mission's validator still run?   | **no** — step 3 needs every field valid, and `crew` isn't; mission rules never see an invalid member                      |
| Passing an already-built member instance? | accepted as-is, the **same object** — not copied, not re-validated by default                                             |

The `loc` tuple is the full path from the root: field name, list index, field name. That is what makes an error inside a 12-member crew findable.

### Where does each rule live? — the design question of the exercise

| Rule                                      | Needs data from                 | Lives in    | Quantifier             |
| ----------------------------------------- | ------------------------------- | ----------- | ---------------------- |
| Mission ID must start with "M"            | the mission only                | the mission | —                      |
| At least one Commander or Captain         | every member's rank             | the mission | ∃ — existence          |
| Long missions (> 365 d): 50 % experienced | duration + every member's years | the mission | condition + proportion |
| All crew members must be active           | every member's status           | the mission | ∀ — universality       |

A member can't know about the other members, and an **inactive member is a perfectly valid member** on its own — it only becomes a problem *on a mission*. That is why all four rules sit on the parent, and why `is_active` stays a plain field on the child. Naming the quantifiers at defense — *"this one is existential, this one is universal, this one only applies under a condition"* — reads as design vocabulary rather than improvisation.

### Interpretation points

- **"50 % experienced" with an odd crew.** With 3 members, "half" is 1.5. *At least half* as a ratio needs 2; the provided generator only guarantees `len(crew) // 2` = 1. Two readings, two different verdicts on the same generated mission — choose one, and be able to defend it with the subject's wording.
- **Boundaries:** "> 365 days" is strict; "5+ years" is ≥ 5.
- **`mission_status`** is a plain `str` with default `"planned"` per the subject. Restricting it (a `Literal` or an enum) goes beyond the requirements — a choice, not an obligation.
- **Output details:** `Budget: $2500.0M` is just a `float` printed as-is — an int `2500` in the input is coerced to `2500.0`. `(commander)` is the enum-printing trap from §2 again.

---

## 4. Feeding real data — the provided tools

The subject ships `data_generator.py`, `data_exporter.py` and a `generated_data/` folder, and authorizes importing their JSON / CSV output. They are **helpers, not deliverables**.

```bash
# inside the activated venv, from the folder holding both tools
python3 data_generator.py      # prints a few random records — writes no file
python3 data_exporter.py       # writes generated_data/ (imports data_generator):
                               #   space_stations, alien_contacts → .json .py .csv
                               #   space_missions                 → .json .py (no CSV: nested crew)
                               #   invalid_stations.json, invalid_contacts.json
```

| What arrives      | Shape                                         | Entry point into a model                                  |
| ----------------- | --------------------------------------------- | --------------------------------------------------------- |
| a JSON file       | `json.load()` → `list[dict[str, Any]]`        | `Model.model_validate(d)` or `Model(**d)`                 |
| a raw JSON string | `str`                                         | `Model.model_validate_json(s)`                            |
| a CSV row         | `dict[str, str]` — **everything is a string** | lax mode coerces; only exported for the two flat datasets |

What the generated data shows about your models:

- Dates are **ISO strings** — the datetime coercion of §1 is exercised on every record.
- The generator **does not guarantee validity** against your rules (see §2 and §3): a rejected "random" record may be your validator working correctly.
- `invalid_stations.json` and `invalid_contacts.json` are **deliberately broken**, often several rules per record — ready-made negative tests.

---

## 5. Module-wide rules & traps

- **Pydantic 2.x, via pip, in a venv** — required for every exercise. The venv is never committed; the reviewer recreates it from a fresh clone:

```bash
python3 -m venv .venv            # isolate
source .venv/bin/activate        # enter (this shell only)
pip install "pydantic>=2,<3"     # the major version is part of the requirement
python3 -c "import pydantic; print(pydantic.VERSION)"   # prove it
```

- **Only the requested files**: `ex0/space_station.py`, `ex1/alien_contact.py`, `ex2/space_crew.py`. Generators, generated data, archives and the venv stay out — checked with `git check-ignore -v` / `git add -An`, not by eye.
- **Python "3.10 or later" cuts both ways:**

| Feature                                 | 3.10      | 3.11+          |
| --------------------------------------- | --------- | -------------- |
| <code>X &#124; None</code>, `list[...]` | ✅         | ✅              |
| `enum.StrEnum`                          | ❌         | ✅              |
| `typing.Self`                           | ❌         | ✅              |
| `f"{member}"` on `(str, Enum)`          | the value | `Class.MEMBER` |

- **No v1 API**, anywhere — the subject names `@validator` explicitly (see the v1 → v2 table in §6.3).
- **Every `mode="after"` validator returns `self`.** Forgetting it only warns — the bug survives the demo.
- **Raise `ValueError`** in validators. `TypeError` escapes unconverted; `assert` vanishes under `-O`.
- **Expected outputs vs `msg`**: field errors match the subject word for word (`Input should be less than or equal to 20`); model-validator errors carry a `Value error, ` prefix the expected output doesn't show.
- **Catch `ValidationError`**, not a bare `Exception` — and remember it *is* a `ValueError`.
- **The demonstrations must not crash.** Each `main()` builds an invalid object *on purpose*: the error is expected, caught, and printed — the program still exits normally.
- **mypy flags wrong-typed literals** passed to a model constructor, even when Pydantic would coerce them at runtime (§1).
- **`extra` defaults to `ignore`**: a misspelled key in the input disappears without a word. Decide whether that is what you want for data you didn't write.
- **Defaults and mutations are not validated** unless you ask (`validate_default`, `validate_assignment`, `frozen`).
- **Run the models against all of `generated_data/`** before the defense — that's where the wrong-type and missing-key paths actually get exercised.
- **Comprehensive annotations** include validator return types and `main() -> None`.

---

## 6. Terminology — every term of the module, defined

Terms in **bold** are the ones an evaluator can legitimately ask you to define on the spot.

### 6.1 Models & fields

| Term                                  | Definition                                                                                           |
| ------------------------------------- | ---------------------------------------------------------------------------------------------------- |
| **Pydantic**                          | A library that validates and converts data at runtime from type annotations; core written in Rust.   |
| **`BaseModel`**                       | The base class: subclass it, annotate attributes, and get a validating `__init__` and serialization. |
| **Field**                             | One annotated attribute of a model — type plus optional constraints and default.                     |
| **`Field(...)`**                      | The function that attaches constraints (`ge`, `max_length`…), a default and metadata to a field.     |
| **Required field**                    | A field with no default — omitting it gives `missing` / `Field required`, even if it accepts `None`. |
| **Default**                           | The value used when the key is absent; the only thing that makes a field omittable.                  |
| **Constraint**                        | A rule on one value beyond its type: bounds, lengths, pattern.                                       |
| **Nested model**                      | A model used as a field type; its data is validated with its own full pipeline.                      |
| **`model_config` / `ConfigDict`**     | Per-model settings: `strict`, `extra`, `validate_assignment`, `use_enum_values`…                     |
| **`model_dump()`**                    | Model → `dict` (nested models become nested dicts).                                                  |
| **`model_dump_json()`**               | Model → JSON string; datetimes become ISO strings.                                                   |
| **`model_validate()`**                | Classmethod: raw `dict` (or object) → validated instance; the typed entry point for external data.   |
| **`model_validate_json()`**           | Classmethod: JSON string → validated instance, parsed in one pass.                                   |
| **`model_json_schema()`**             | The JSON Schema generated from the model — the same declaration, now as documentation.               |
| **Enum member vs value**              | `ContactType.RADIO` (the member, an object) vs `"radio"` (its value, what the JSON contains).        |
| **`dataclass_transform`**             | PEP 681 decorator that tells type checkers a class builds its `__init__` from its annotations.       |
| **`Annotated[T, Field(...)]`**        | The v2-favoured spelling: a type and its constraints as one reusable name.                           |
| **`default_factory`**                 | A callable producing a field's default at construction time.                                         |
| **`extra`**                           | What to do with unknown input keys: `ignore` (**default**), `forbid`, `allow`.                       |
| **`frozen`**                          | Instances become immutable and hashable; assignment raises `frozen_instance`.                        |
| **`validate_assignment`**             | Re-validate on attribute assignment; **off** by default.                                             |
| **`validate_default`**                | Run defaults through their own constraints; **off** by default.                                      |
| **`revalidate_instances`**            | Whether an already-built child model is checked again; `"never"` by default.                         |
| **`use_enum_values`**                 | Store the enum's value instead of the member — the runtime type then differs from the annotation.    |
| **`AwareDatetime` / `NaiveDatetime`** | Datetime types that require / forbid timezone information.                                           |
| **`StrictInt` / `StrictStr`**         | Types that refuse coercion, field by field.                                                          |
| **`pydantic-core`**                   | The Rust engine a model is compiled into, once, at class creation.                                   |
| **Pydantic mypy plugin**              | Optional mypy extension; plain mypy already sees the constructor through `dataclass_transform`.      |

### 6.2 Validation & errors

| Term                      | Definition                                                                                                     |
| ------------------------- | -------------------------------------------------------------------------------------------------------------- |
| **Validation**            | Checking that data satisfies a schema — in Pydantic, done by constructing the model.                           |
| **Coercion**              | Converting an input to the declared type when it loses nothing (`"6"` → `6`).                                  |
| **Lax mode**              | The default: coercion allowed.                                                                                 |
| **Strict mode**           | `ConfigDict(strict=True)`: the input must already be the right type.                                           |
| **`ValidationError`**     | The single exception raised when construction fails; holds every error; subclasses `ValueError`.               |
| **Error dict**            | One entry of `e.errors()`: `type`, `loc`, `msg`, `input`, `ctx`.                                               |
| **`loc`**                 | The path to the failing value: `('crew', 1, 'age')`; empty `()` for a model-level error.                       |
| **`msg`**                 | The human sentence of one error — what the subject's expected outputs show.                                    |
| **`type`** (of an error)  | A stable machine identifier: `less_than_equal`, `missing`, `value_error`…                                      |
| **Field validator**       | `@field_validator`: custom logic on one field's value.                                                         |
| **Model validator**       | `@model_validator`: custom logic on the whole model.                                                           |
| **`mode="before"`**       | Runs on raw input before field parsing — a classmethod receiving the data.                                     |
| **`mode="after"`**        | Runs on the built instance — receives `self`, must return `self`.                                              |
| **`mode="wrap"`**         | Receives the raw input and a `handler`; runs code before and after the inner validation.                       |
| **Parsing vs validating** | Parsing turns untyped input into a typed object (or refuses); validating only answers yes/no. Pydantic parses. |
| **Invariant**             | A property true of every instance of a type, by construction.                                                  |
| **Cross-field rule**      | A business rule that involves two or more fields; impossible to express with `Field()` alone.                  |
| **Business rule**         | A domain constraint ("physical contact must be verified"), as opposed to a type or range constraint.           |
| **Implication (A ⇒ B)**   | The logical shape of every ex1/ex2 rule: broken only when A holds and B doesn't.                               |
| **Fail fast vs collect**  | Stopping at the first broken rule vs reporting all of them; fields are collected, a validator is fail-fast.    |
| **Boundary validation**   | Validating external data once, where it enters, so the rest of the code can trust it.                          |

### 6.3 Pydantic v1 → v2 vocabulary

| Pydantic v1 (❌ here)           | Pydantic v2 (✅)                              |
| ------------------------------ | -------------------------------------------- |
| `@validator`                   | `@field_validator`                           |
| `@root_validator`              | `@model_validator`                           |
| `class Config:`                | `model_config = ConfigDict(...)`             |
| `.dict()` / `.json()`          | `.model_dump()` / `.model_dump_json()`       |
| `parse_obj()` / `parse_raw()`  | `model_validate()` / `model_validate_json()` |
| `.schema()`                    | `.model_json_schema()`                       |
| `Optional[X]` implies `= None` | `Optional[X]` is still **required**          |

---

## 7. Concept cheat-sheet (one-sentence definitions)

| Keyword                         | One-sentence definition to say out loud                                                                                      |
| ------------------------------- | ---------------------------------------------------------------------------------------------------------------------------- |
| **TYPE HINTS AT RUNTIME**       | Python ignores them; Pydantic reads them and turns them into a parser.                                                       |
| **WHERE A RULE BELONGS**        | One value → `Field`; two values or more → a model validator.                                                                 |
| **WHY NOT HAND-WRITTEN IFS**    | One declarative place, every error at once, a JSON Schema for free, compiled once into a Rust core.                          |
| **BASEMODEL**                   | Subclass, annotate, and the constructor becomes the validation — valid object or no object.                                  |
| **FIELD**                       | Where a type gets its constraints, default and description.                                                                  |
| **INCLUSIVE BOUNDS**            | `ge`/`le` include the limit, `gt`/`lt` exclude it — read the subject's wording to pick.                                      |
| **OPTIONAL ≠ OMITTABLE**        | `Optional` accepts `None`; only a default lets the key be missing.                                                           |
| **COERCION**                    | Lax mode converts when nothing is lost (`"6"` → `6`) and refuses when it would be (`6.5` → `int`).                           |
| **BOOL IS NOT TRUTHINESS**      | Pydantic parses a fixed vocabulary (`"false"`, `"off"`, `"0"`…) and rejects the rest — unlike `bool("False")`.               |
| **STRING → DATETIME**           | ISO 8601 strings and Unix timestamps parse; `15/01/2024` doesn't — it is not an accepted format, and Pydantic never guesses. |
| **VALIDATIONERROR**             | One exception, every field error inside, each with `type`, `loc`, `msg`; it is a `ValueError`.                               |
| **FIELD ERRORS ARE COLLECTED**  | All broken fields are reported together, not just the first.                                                                 |
| **MODEL_VALIDATOR (AFTER)**     | Cross-field rules on a fully built `self` — raise `ValueError`, or return `self`.                                            |
| **AFTER NEVER SEES BAD FIELDS** | If any field fails, the model validator doesn't run at all.                                                                  |
| **SPLITTING DOESN'T COLLECT**   | Several model validators run in order, and the first raise stops the rest.                                                   |
| **DEFAULTS AREN'T VALIDATED**   | Unless `validate_default=True` — a default may legally break its own constraint.                                             |
| **MUTATION ISN'T VALIDATED**    | Validation runs at construction; `validate_assignment=True` or `frozen=True` if you need more.                               |
| **`extra` DEFAULTS TO IGNORE**  | Unknown input keys are silently dropped until `extra="forbid"`.                                                              |
| **"VALUE ERROR, " PREFIX**      | A `ValueError` from a validator reaches `msg` prefixed; the original is kept in `ctx`.                                       |
| **NO ASSERT IN VALIDATORS**     | `python -O` strips asserts, and the rule silently disappears.                                                                |
| **@VALIDATOR IS V1**            | Deprecated since 2.0, forbidden by the subject — `@field_validator` / `@model_validator` replace it.                         |
| **ENUM FIELD**                  | Input matched on the exact value, stored as the member.                                                                      |
| **`use_enum_values` COST**      | The field holds a `str` while mypy still sees the enum — `.value` type-checks and crashes.                                   |
| **ENUM PRINTING TRAP**          | `f"{member}"` of a `(str, Enum)` is the value on 3.10 and `Class.MEMBER` from 3.11 — `.value` is stable.                     |
| **NESTED MODEL**                | A model as a field type; each element is validated by its own model, recursively.                                            |
| **ERROR PATH**                  | `loc` like `('crew', 1, 'age')` locates a failure anywhere in the tree.                                                      |
| **CHILD FAILS → PARENT FAILS**  | One bad member invalidates the whole mission, and the mission's rules never run.                                             |
| **RULES ON THE PARENT**         | A rule that needs several members (∃, ∀, proportions) can only live on the model that holds the list.                        |
| **MYPY VS COERCION**            | mypy checks constructor arguments against annotations; data typed `Any` from JSON is what Pydantic is for.                   |
| **PARSE, DON'T VALIDATE**       | Validation's output is a trustworthy typed object, built once at the boundary.                                               |

---

## 8. Worth reading — before and during

### 8.1 The books already on the shelf — `42.secret.repo/_books/`

Neither book teaches Pydantic itself — both point at it as the answer to a gap they describe. Read them for *why* the library exists; the official docs cover *how*.

#### Effective Python — Slatkin, 3rd ed. 2024 *(PDF page = book page **+ 27**)*

| Item                                                                               | Book p. | For                                                                                               |
| ---------------------------------------------------------------------------------- | ------- | ------------------------------------------------------------------------------------------------- |
| **51 — Prefer dataclasses for Defining Lightweight Classes**                       | **217** | the stdlib sibling of `BaseModel` — and the page that names pydantic as the community alternative |
| **29 — Compose Classes Instead of Deeply Nesting Dictionaries, Lists, and Tuples** | **127** | ex2 in one argument: nested dicts → nested typed objects                                          |
| **81 — assert Internal Assumptions and raise Missed Expectations**                 | **404** | why a validator raises instead of asserting                                                       |
| 56 — Prefer dataclasses for Creating Immutable Objects                             | 250     | the "a validated object can become invalid later" question, from the other side                   |
| 52 — Use @classmethod Polymorphism to Construct Objects Generically                | 230     | the pattern behind `model_validate()` as an alternative constructor                               |
| 32 — Prefer Raising Exceptions to Returning None                                   | 142     | why construction fails loudly instead of returning a half-object                                  |
| 121 — Define a Root Exception to Insulate Callers from APIs                        | 595     | `ValidationError` as one root exception for every failure of one API                              |
| 62 — Validate Subclasses with `__init_subclass__`                                  | 285     | how a library can act on your class the moment its body is defined                                |
| 60 — Use Descriptors for Reusable @property Methods                                | 274     | the hand-made way to validate on assignment — what `validate_assignment` automates                |
| 124 — Consider Static Analysis via typing to Obviate Bugs                          | 613     | the static half of the mypy-vs-runtime question                                                   |
| 85 — Beware of Catching the Exception Class                                        | 416     | catch `ValidationError`, not everything                                                           |

#### Fluent Python — Ramalho, 2nd ed. 2022 *(PDF page = book page **+ 30**)*

| Section                                         | Book p.  | For                                                                                                                    |
| ----------------------------------------------- | -------- | ---------------------------------------------------------------------------------------------------------------------- |
| **Ch 5 — Data Class Builders**                  | **163**  | `namedtuple`, `NamedTuple`, `@dataclass` — the family `BaseModel` extends                                              |
| **Ch 5 — Type Hints 101 → *No Runtime Effect*** | **173**  | the exact gap Pydantic fills; read with *The Meaning of Variable Annotations* (p. 175)                                 |
| Ch 5 — Field Options / Post-init Processing     | 180, 183 | `default_factory` and `__post_init__` — the dataclass ancestors of `Field()` and `model_validator`                     |
| Ch 5 — Data Class as a Code Smell               | 190      | when a pure data holder is the wrong design                                                                            |
| Ch 15 — TypedDict                               | 526      | ends on p. 533: *"TypedDict is absolutely not a replacement for data validation at runtime. For that, use pydantic."*  |
| Ch 15 — Reading Type Hints at Runtime           | 537      | how a library like Pydantic can read your annotations at all                                                           |
| Ch 15 — Problems with Annotations at Runtime    | 538      | why the FastAPI and Pydantic maintainers pushed back on postponed annotations — the deepest "how does it work?" answer |

### 8.2 A reading order that fits the project

| When                                  | Read                                                                                                                                                                                     |
| ------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Before writing anything** (~30 min) | Fluent **Ch 5 *No Runtime Effect*** (173), then Pydantic's *Models* page                                                                                                                 |
| **During ex0**                        | Pydantic *Fields* + the *Conversion Table* — it is the ex0 *Think About*, answered type by type                                                                                          |
| **During ex1**                        | Pydantic *Validators* (model validators section) + Effective **Item 81** (404)                                                                                                           |
| **During ex2**                        | Effective **Item 29** (127) + the nested-models part of Pydantic *Models*                                                                                                                |
| **Before the defense** ⭐              | Fluent Ch 15 *TypedDict* (526–533) and *Annotations at Runtime* (537–540) — "why not TypedDict?" and "how does it read hints at runtime?" — then rehearse §0's pipeline diagram out loud |

### 8.3 From these notes (in order of usefulness)

| Doc                                                                                  | Why, for this project                                                                             |
| ------------------------------------------------------------------------------------ | ------------------------------------------------------------------------------------------------- |
| [python_classes.md](../../02_Python/02_syntax_flow/python_classes.md)                | classes, class attributes, `@classmethod` — the ground `BaseModel` builds on                      |
| [python_custom_exceptions.md](../../02_Python/04_errors/python_custom_exceptions.md) | an exception carrying a message plus extra data — exactly what `ValidationError` is, structurally |
| [python_try_except_raise.md](../../02_Python/04_errors/python_try_except_raise.md)   | the shape of every `main()` in this module: expected failure, caught, reported                    |
| [python_venv.md](../../02_Python/01_tooling/python_venv.md)                          | the mandatory venv and `pip install` of the subject                                               |
| [Python_8_concepts.md](Python_8_concepts.md)                                         | the venv / dependency / reproducibility module this one stands on                                 |
| [python_floats.md](../../02_Python/03_data_types/python_floats.md)                   | comparing floats at a threshold — `0.0-100.0` bounds, `> 7.0` signals                             |
| [Python_5_concepts.md](Python_5_concepts.md)                                         | nominal vs structural typing, ABCs and Protocols — the typing vocabulary Pydantic sits on         |
| [python_data_model.md](../../02_Python/03_data_types/python_data_model.md)           | what properties a type can have, and the invariants that tie them together                        |
| [python_naming.md](../../02_Python/05_style/python_naming.md)                        | field names *are* a model's public API — they end up in `model_dump()` and the JSON Schema        |

### 8.4 Official docs (short, worth the detour)

- [Pydantic — Why use Pydantic](https://pydantic.dev/docs/validation/latest/get-started/why/) — the library's own pitch; one page.
- [Pydantic — Models](https://pydantic.dev/docs/validation/latest/concepts/models/) — `BaseModel`, nested models, `model_validate`.
- [Pydantic — Fields](https://pydantic.dev/docs/validation/latest/concepts/fields/) — every `Field()` keyword.
- [Pydantic — Validators](https://pydantic.dev/docs/validation/latest/concepts/validators/) — before / after / wrap, field vs model; the ex1 reference.
- [Pydantic — Conversion Table](https://pydantic.dev/docs/validation/latest/concepts/conversion_table/) — what lax and strict mode accept, per type.
- [Pydantic — Validation Errors](https://pydantic.dev/docs/validation/latest/errors/validation_errors/) — every error `type`, with an example.
- [Pydantic — Strict Mode](https://pydantic.dev/docs/validation/latest/concepts/strict_mode/) — turning coercion off.
- [Pydantic — Serialization](https://pydantic.dev/docs/validation/latest/concepts/serialization/) — `model_dump` and friends.
- [Pydantic — Migration Guide](https://pydantic.dev/docs/validation/latest/get-started/migration/) — the v1 → v2 table of §6.3, complete.
- [Pydantic — mypy](https://pydantic.dev/docs/validation/latest/integrations/dev-tools/mypy/) — the optional plugin, and what plain mypy sees.
- [`enum`](https://docs.python.org/3/library/enum.html) and [`datetime`](https://docs.python.org/3/library/datetime.html) — the two stdlib modules the models lean on.
- [PEP 681 — Data Class Transforms](https://peps.python.org/pep-0681/) — why mypy checks a `BaseModel` constructor like a dataclass.

### 8.5 Worth the detour

- Alexis King, [*Parse, don't validate*](https://lexi-lambda.github.io/blog/2019/11/05/parse-don-t-validate/) — the essay behind the whole module. Not Python, and it doesn't matter: a successfully parsed value carries its guarantee in its type. Fifteen minutes, and it gives you the framing of §0.
- [FastAPI](https://fastapi.tiangolo.com/) — where Pydantic actually gets used: request bodies are models, and the generated API docs come from `model_json_schema()`. The first tutorial page shows *why* the library exists.
- Percival & Gregory, [*Architecture Patterns with Python*](https://www.cosmicpython.com/) (free online) — where validated models sit in a real application: at the edge, never in the middle.

---
