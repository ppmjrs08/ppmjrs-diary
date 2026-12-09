"""A single-process JSON snapshot store for a small local teaching demo."""

import json
import os
import threading
from pathlib import Path

from langgraph.store.base import ListNamespacesOp, PutOp, SearchOp
from langgraph.store.memory import InMemoryStore


class JsonSnapshotStore(InMemoryStore):
    """Persist through the public Store operations; no access to private _data.

    Atomic replacement protects one writer. Multiple processes must not write
    the same file concurrently. Use a database Store for a deployed service.
    """

    def __init__(self, path):
        super().__init__()
        self.path = Path(path)
        self._snapshot_lock = threading.RLock()
        if self.path.exists():
            rows = json.loads(self.path.read_text(encoding="utf-8"))
            super().batch([PutOp(tuple(r["namespace"]), r["key"], r["value"])
                           for r in rows])

    def batch(self, ops):
        ops = list(ops)
        with self._snapshot_lock:
            results = super().batch(ops)
            if any(isinstance(op, PutOp) for op in ops):
                rows, offset = [], 0
                while True:
                    namespaces = super().batch([ListNamespacesOp(limit=100, offset=offset)])[0]
                    for namespace in namespaces:
                        item_offset = 0
                        while True:
                            items = super().batch([SearchOp(namespace, limit=100, offset=item_offset)])[0]
                            # Search also includes nested namespaces; serialize each only once.
                            rows.extend({"namespace": list(item.namespace), "key": item.key,
                                         "value": item.value}
                                        for item in items if item.namespace == namespace)
                            if len(items) < 100:
                                break
                            item_offset += 100
                    if len(namespaces) < 100:
                        break
                    offset += 100
                self.path.parent.mkdir(parents=True, exist_ok=True)
                temporary = self.path.with_suffix(self.path.suffix + ".tmp")
                temporary.write_text(json.dumps(rows, ensure_ascii=False, indent=2), encoding="utf-8")
                os.chmod(temporary, 0o600)
                os.replace(temporary, self.path)
            return results

    async def abatch(self, ops):
        # A small local snapshot is synchronous; avoid an executor lifecycle for it.
        return self.batch(list(ops))
