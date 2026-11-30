
RUN=uv run
PYTHON=python -m
TOCLEAN=.mypy_cache

run:
	$(RUN) $(PYTHON)

install:
	uv sync

run-index:
	$(RUN) $(PYTHON) src index --max_chunk_size 2000

run-search:
	$(RUN) $(PYTHON) src search "question acerca de?" --k 5

clean:
	find . -name __pycache__ -type d -prune -exec rm -rf {} +
	rm -rf $(TOCLEAN)