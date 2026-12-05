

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

- https://docs.python.org/3/library/importlib.html#importlib.util.find_spec
> 	Virtual environments place a `pyvenv.cfg` file in their prefix, which causes [`sys.prefix`](https://docs.python.org/3/library/sys.html#sys.prefix "sys.prefix") and [`sys.exec_prefix`](https://docs.python.org/3/library/sys.html#sys.exec_prefix "sys.exec_prefix") to point to them, instead of the base installation.
## ex1

```bash
# Get version compatible with 3.10
pip index versions pandas --python-version 3.10 | head -1
pip index versions numpy --python-version 3.10 | head -1
pip index versions matplotlib --python-version 3.10 | head -1
```

#### Poetry

```bash

poetry install # install dependencies in project venv
poetry run python3 ./loading.py # run command inside venv
eval $(poetry env activate) # activate venv
poetry add numpy@2.2.1 # add deps to petry config
poetry new poetry-demo #create new project (Folders + pyproject.toml)

```

- https://python-poetry.org/docs/basic-usage/
- https://python-poetry.org/docs/configuration/#virtualenvsin-project
	- Allows to create venv in .venv inside project folder
#### importlib

- https://docs.python.org/3/library/importlib.html#importing-programmatically
- https://docs.python.org/3/library/importlib.html#importlib.util.find_spec
- https://docs.python.org/3.10/library/importlib.metadata.html

#### numpy

- https://numpy.org/doc/stable/reference/random/generator.html
- 
- https://www.geeksforgeeks.org/python/introduction-to-numpy/
- https://www.geeksforgeeks.org/python/numpy-tutorial/

#### Pandas

- https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.groupby.html
- https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.agg.html
- https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.value_counts.html
- 
#### matplotlib
- https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.figure.html
- https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.pie.html
- https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.bar.html

## ex2

- https://www.geeksforgeeks.org/python/using-python-environment-variables-with-python-dotenv/
##### py: get folder of py script runned

```python
os.path.dirname(__file__)
```
