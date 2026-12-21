# A GitHub-futás a teszteket SHARD=i/n szerint részekre osztja (i = 0..n-1); helyben, SHARD nélkül minden teszt fut.
import os


def pytest_collection_modifyitems(config, items):
    shard = os.environ.get('SHARD')
    if not shard:
        return
    i, n = (int(x) for x in shard.split('/'))
    rest = [t for k, t in enumerate(items) if k % n != i]
    items[:] = [t for k, t in enumerate(items) if k % n == i]
    config.hook.pytest_deselected(items=rest)
