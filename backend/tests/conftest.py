"""Test harness: stubs TensorFlow and Supabase, then imports the real app.

Run from the backend folder:  python -m pytest tests -q
"""
import io
import os
import sys
import types
import uuid
from unittest.mock import MagicMock

import numpy as np
import pytest
from PIL import Image

BACKEND = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, BACKEND)
os.environ.setdefault("SUPABASE_URL", "https://example.supabase.co")
os.environ.setdefault("SUPABASE_SERVICE_ROLE", "service-role-test-key")

# 1. TensorFlow stub: the tests check routing, auth and validation, not model accuracy.
for name in [
    "tensorflow",
    "tensorflow.keras",
    "tensorflow.keras.applications",
    "tensorflow.keras.applications.efficientnet",
    "tensorflow.keras.layers",
    "tensorflow.keras.models",
]:
    sys.modules[name] = MagicMock(name=name)


# 2. In-memory Supabase fake, installed BEFORE app.db runs create_client,
#    so no real client (and no real key validation) is ever built in tests.
class Result:
    def __init__(self, data):
        self.data = data


class FakeDB:
    def __init__(self):
        self.rows = []
        self.fail_insert = False
        self.clock = 0

    def table(self, name):
        return Query(self)


class Query:
    def __init__(self, db):
        self.db = db
        self.op = None
        self.payload = None
        self.filters = []
        self.desc = False
        self.limit_n = None

    def insert(self, entry):
        self.op, self.payload = "insert", entry
        return self

    def select(self, _cols):
        self.op = "select"
        return self

    def delete(self):
        self.op = "delete"
        return self

    def eq(self, col, val):
        self.filters.append((col, val))
        return self

    def order(self, col, desc=False):
        self.desc = desc
        return self

    def limit(self, n):
        self.limit_n = n
        return self

    def _match(self, row):
        return all(row.get(c) == v for c, v in self.filters)

    def execute(self):
        db = self.db
        if self.op == "insert":
            if db.fail_insert:
                raise RuntimeError("database unavailable")
            db.clock += 1
            row = dict(self.payload, id=str(uuid.uuid4()),
                       created_at=f"2026-12-22T10:{db.clock:02d}:00+00:00")
            db.rows.append(row)
            return Result([row])
        if self.op == "select":
            rows = sorted([r for r in db.rows if self._match(r)],
                          key=lambda r: r["created_at"], reverse=self.desc)
            if self.limit_n:
                rows = rows[: self.limit_n]
            return Result([dict(r) for r in rows])
        if self.op == "delete":
            gone = [r for r in db.rows if self._match(r)]
            db.rows = [r for r in db.rows if not self._match(r)]
            return Result(gone)
        raise AssertionError(f"unexpected op {self.op}")


class FakeAuth:
    TOKENS = {"tok-alice": "user-alice", "tok-bob": "user-bob"}

    def get_user(self, jwt=None):
        uid = self.TOKENS.get(jwt)
        if uid is None:
            return None
        return types.SimpleNamespace(user=types.SimpleNamespace(id=uid))


class FakeClient:
    def __init__(self, db):
        self.db = db
        self.auth = FakeAuth()

    def table(self, name):
        return self.db.table(name)


DB = FakeDB()
FAKE = FakeClient(DB)

import supabase as _supabase_pkg  # noqa: E402

_supabase_pkg.create_client = lambda url, key, *args, **kwargs: FAKE

# 3. Model layer: fake feature extractor and fake XGBoost classifiers.
import app.model_common as model_common  # noqa: E402


class FakeExtractor:
    def predict(self, arr, verbose=0):
        return np.zeros((1, 1280), dtype=np.float32)


model_common.get_feature_extractor = lambda: FakeExtractor()


class FakeXGB:
    def __init__(self, p):
        self.p = p

    def predict_proba(self, X):
        return np.array([[1 - self.p, self.p]])


# Probability the fake XGBoost assigns to "positive" for each model file.
FAKE_PROBS = {"xgb_ai_generated.joblib": 0.9, "xgb_edited.joblib": 0.2}


def fake_load(path, label):
    base = os.path.basename(path)
    if base in FAKE_PROBS:
        return FakeXGB(FAKE_PROBS[base])
    return None  # scalers absent -> IdentityScaler


model_common._load_joblib = fake_load

import app.main as main_mod  # noqa: E402


@pytest.fixture(autouse=True)
def reset_db():
    DB.rows.clear()
    DB.fail_insert = False
    main_mod.ai_detector.xgb = FakeXGB(FAKE_PROBS["xgb_ai_generated.joblib"])
    main_mod.edit_detector.xgb = FakeXGB(FAKE_PROBS["xgb_edited.joblib"])
    yield


def png_bytes(size=(64, 64)):
    buf = io.BytesIO()
    Image.new("RGB", size, (120, 80, 40)).save(buf, format="PNG")
    return buf.getvalue()


@pytest.fixture
def client():
    from fastapi.testclient import TestClient
    return TestClient(main_mod.app)


@pytest.fixture
def db():
    return DB
