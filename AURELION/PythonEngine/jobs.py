"""One worker runs one job at a time."""
import json, queue, shutil, threading, uuid

from storage import now, versions

class Jobs:
    def __init__(self, storage, compute, latest):
        self.storage, self.compute, self.latest = storage, compute, latest
        self.pending, self.lock = queue.Queue(), threading.Lock()
        self.cancelled, self.paused = set(), set()
        threading.Thread(target=self._work, daemon=True).start()

    def submit(self, settings):
        run_id = uuid.uuid4().hex[:10]
        self.storage.execute(
            "INSERT INTO runs(id,created_at,settings,seed,versions,state,step,progress) "
            "VALUES (?,?,?,?,?,'queued','Waiting',0)",
            (run_id, now(), json.dumps(settings), settings["data_seed"], versions()))
        self.pending.put((run_id, settings))
        return run_id

    def control(self, run_id, action):
        with self.lock:
            run = self.storage.get_run(run_id)
            if not run or run["state"] not in ("queued", "running", "paused"):
                return False
            if action == "cancel":
                self.cancelled.add(run_id)
                self.storage.update(run_id, state="cancelled")
            elif action == "pause":
                self.paused.add(run_id)
                self.storage.update(run_id, state="paused")
            else:
                self.paused.discard(run_id)
                self.storage.update(run_id, state="running")
            return True

    def _checkpoint(self, run_id):
        while run_id in self.paused and run_id not in self.cancelled:
            threading.Event().wait(0.1)
        return run_id not in self.cancelled

    def _work(self):
        while True:
            run_id, settings = self.pending.get()
            try:
                if not self._checkpoint(run_id):
                    continue
                self.storage.update(run_id, state="running", step="Searching", progress=0.1)
                result = self.compute(settings)
                if not self._checkpoint(run_id):
                    shutil.rmtree(result["folder"], ignore_errors=True)
                    continue
                with self.lock:  # cancel cannot slip in while saving
                    if run_id not in self.cancelled:
                        result["run_id"] = run_id
                        self.storage.complete(run_id, result)
                        self.latest.write_text(json.dumps(result))
            except Exception as error:
                self.storage.update(run_id, state="failed", error=str(error))
