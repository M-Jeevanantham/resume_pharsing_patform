"""Process-local controls. Never record requester identity or raw URLs."""
from collections import Counter, OrderedDict
from time import monotonic



class Monitor:
    def __init__(self):
        self.windows = OrderedDict()
        self.metrics = Counter()

    def allowed(self, request):
        path = request.url.path.rstrip("/")
        if path in {"/api/v1/auth/login", "/api/v1/auth/register", "/api/v1/auth/google/login"}:
            group, limit = "auth", 30
        elif path in {"/api/v1/resumes/upload", "/api/v1/resumes/validate", "/api/v1/resumes/extract"}:
            group, limit = "resume", 60
        else:
            return True
        key = (request.client.host if request.client else "unknown", group)
        start, count = self.windows.pop(key, (monotonic(), 0))
        if monotonic() - start >= 60:
            start, count = monotonic(), 0
        while len(self.windows) >= 4096:
            self.windows.popitem(last=False)
        self.windows[key] = start, count + 1
        if count >= limit:
            request.scope["limited_route"] = path  # Only the fixed paths above can reach here.
        return count < limit

    def record(self, status, start):
        elapsed = int((monotonic() - start) * 1000)
        self.metrics["requests"] += 1
        self.metrics["elapsed_ms"] += elapsed
        if status >= 400:
            self.metrics["failures"] += 1
        if status == 429:
            self.metrics["limited"] += 1
