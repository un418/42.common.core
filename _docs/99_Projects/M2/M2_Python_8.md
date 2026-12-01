## ex0

- https://stackoverflow.com/questions/1871549/how-to-determine-if-python-is-running-inside-a-virtualenv
- https://docs.python.org/3/library/sys.html#sys.base_prefix
- https://docs.python.org/3/library/sys.html#sys.base_prefix
  
- https://docs.python.org/3/library/venv.html
	- Lot of usefull info for ex0.

### Venv environment variables (diff)

Compare environment variables before and after activating the venv (from `ex0/`):

```sh
diff -u <(env | sort) <(source matrix_env/bin/activate && env | sort)
```

`<(command)`: the shell gives `diff` a path from which to read the command output, without creating a temporary file.

## ex1

```bash
# Get version compatible with 3.10
pip index versions pandas --python-version 3.10 | head -1
pip index versions numpy --python-version 3.10 | head -1
pip index versions matplotlib --python-version 3.10 | head -1
```

## Check if module imported

- https://docs.python.org/3/library/importlib.html#importing-programmatically

```python
https://docs.python.org/3/library/importlib.html#importing-programmatically
```

## ex2

- https://www.geeksforgeeks.org/python/using-python-environment-variables-with-python-dotenv/