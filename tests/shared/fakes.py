from types import SimpleNamespace


class FakeResponse:
    def __init__(self, payload=None):
        self.body = SimpleNamespace(to_map=lambda: payload or {"RequestId": "req-test"})


class DryRunOperation(Exception):
    def __init__(self):
        super().__init__("DryRunOperation")
        self.code = "DryRunOperation"
        self.message = "Request validated by DryRun"


class FakeOpenAPIClient:
    def __getattr__(self, name):
        def _call(req=None):
            dry_run = getattr(req, "dry_run", False)
            if dry_run:
                raise DryRunOperation()
            return FakeResponse({"RequestId": "req-test", "method": name})

        return _call


class FakeTairPipeline:
    def __init__(self):
        self.calls = []

    def get(self, key):
        self.calls.append(("get", key))
        return self

    def set(self, key, value):
        self.calls.append(("set", key, value))
        return self

    def hset(self, key, *args, **kwargs):
        self.calls.append(("hset", key, args, kwargs))
        return self

    def rpush(self, key, *values):
        self.calls.append(("rpush", key, values))
        return self

    def sadd(self, key, *members):
        self.calls.append(("sadd", key, members))
        return self

    def zadd(self, key, mapping):
        self.calls.append(("zadd", key, mapping))
        return self

    def execute(self):
        return ["OK"] * max(1, len(self.calls))


class FakeTairClient:
    def __init__(self):
        self.raise_on = None

    def pipeline(self, transaction=False):
        return FakeTairPipeline()

    def delete(self, *keys):
        self._maybe_raise("delete")
        return len(keys)

    def exists(self, *keys):
        self._maybe_raise("exists")
        return len(keys)

    def expire(self, key, seconds):
        self._maybe_raise("expire")
        return 1

    def expireat(self, key, ts):
        self._maybe_raise("expireat")
        return 1

    def persist(self, key):
        self._maybe_raise("persist")
        return 1

    def ttl(self, key):
        self._maybe_raise("ttl")
        return 60

    def pttl(self, key):
        self._maybe_raise("pttl")
        return 60000

    def type(self, key):
        self._maybe_raise("type")
        return "string"

    def rename(self, key, new_key):
        self._maybe_raise("rename")
        return True

    def renamenx(self, key, new_key):
        self._maybe_raise("renamenx")
        return 1

    def keys(self, pattern="*"):
        self._maybe_raise("keys")
        return ["mcp:test:key1"]

    def scan(self, cursor=0, **kwargs):
        self._maybe_raise("scan")
        return (0, ["mcp:test:key1", "mcp:test:key2"])

    def dbsize(self):
        self._maybe_raise("dbsize")
        return 2

    def info(self, section=None):
        self._maybe_raise("info")
        return {"section": section or "all"}

    def ping(self):
        self._maybe_raise("ping")
        return "PONG"

    def flushdb(self):
        self._maybe_raise("flushdb")
        return True

    def flushall(self):
        self._maybe_raise("flushall")
        return True

    def set(self, key, value):
        self._maybe_raise("set")
        return True

    def setex(self, key, ex, value):
        self._maybe_raise("setex")
        return True

    def setnx(self, key, value):
        self._maybe_raise("setnx")
        return 1

    def get(self, key):
        self._maybe_raise("get")
        return "value"

    def getex(self, key, **kwargs):
        self._maybe_raise("getex")
        return "value"

    def append(self, key, value):
        self._maybe_raise("append")
        return 7

    def strlen(self, key):
        self._maybe_raise("strlen")
        return 5

    def mget(self, keys):
        self._maybe_raise("mget")
        return ["v"] * len(keys)

    def mset(self, mapping):
        self._maybe_raise("mset")
        return True

    def incr(self, key):
        self._maybe_raise("incr")
        return 2

    def incrby(self, key, amount):
        self._maybe_raise("incrby")
        return amount

    def decr(self, key):
        self._maybe_raise("decr")
        return 0

    def decrby(self, key, amount):
        self._maybe_raise("decrby")
        return -amount

    def incrbyfloat(self, key, amount):
        self._maybe_raise("incrbyfloat")
        return amount

    def hset(self, key, *args, **kwargs):
        self._maybe_raise("hset")
        return 1

    def hget(self, key, field):
        self._maybe_raise("hget")
        return "value"

    def hmget(self, key, fields):
        self._maybe_raise("hmget")
        return ["v"] * len(fields)

    def hgetall(self, key):
        self._maybe_raise("hgetall")
        return {"f": "v"}

    def hdel(self, key, *fields):
        self._maybe_raise("hdel")
        return len(fields)

    def hexists(self, key, field):
        self._maybe_raise("hexists")
        return 1

    def hlen(self, key):
        self._maybe_raise("hlen")
        return 1

    def hkeys(self, key):
        self._maybe_raise("hkeys")
        return ["f1"]

    def hvals(self, key):
        self._maybe_raise("hvals")
        return ["v1"]

    def hincrby(self, key, field, amount):
        self._maybe_raise("hincrby")
        return amount

    def hincrbyfloat(self, key, field, amount):
        self._maybe_raise("hincrbyfloat")
        return amount

    def lpush(self, key, *values):
        self._maybe_raise("lpush")
        return len(values)

    def rpush(self, key, *values):
        self._maybe_raise("rpush")
        return len(values)

    def lpop(self, key, count=None):
        self._maybe_raise("lpop")
        if count is None:
            return "v"
        return ["v"] * count

    def rpop(self, key, count=None):
        self._maybe_raise("rpop")
        if count is None:
            return "v"
        return ["v"] * count

    def lrange(self, key, start, stop):
        self._maybe_raise("lrange")
        return ["v1", "v2"]

    def llen(self, key):
        self._maybe_raise("llen")
        return 2

    def lindex(self, key, index):
        self._maybe_raise("lindex")
        return "v"

    def lset(self, key, index, value):
        self._maybe_raise("lset")
        return True

    def linsert(self, key, where, pivot, value):
        self._maybe_raise("linsert")
        return 3

    def lrem(self, key, count, value):
        self._maybe_raise("lrem")
        return 1

    def ltrim(self, key, start, stop):
        self._maybe_raise("ltrim")
        return True

    def sadd(self, key, *members):
        self._maybe_raise("sadd")
        return len(members)

    def srem(self, key, *members):
        self._maybe_raise("srem")
        return len(members)

    def smembers(self, key):
        self._maybe_raise("smembers")
        return {"m1", "m2"}

    def sismember(self, key, member):
        self._maybe_raise("sismember")
        return 1

    def scard(self, key):
        self._maybe_raise("scard")
        return 2

    def spop(self, key, count=1):
        self._maybe_raise("spop")
        if count == 1:
            return "m1"
        return ["m1", "m2"]

    def srandmember(self, key, count=1):
        self._maybe_raise("srandmember")
        if count == 1:
            return "m1"
        return ["m1", "m2"]

    def sunion(self, *keys):
        self._maybe_raise("sunion")
        return {"a", "b"}

    def sinter(self, *keys):
        self._maybe_raise("sinter")
        return {"a"}

    def sdiff(self, *keys):
        self._maybe_raise("sdiff")
        return {"b"}

    def zadd(self, key, mapping):
        self._maybe_raise("zadd")
        return len(mapping)

    def zrem(self, key, *members):
        self._maybe_raise("zrem")
        return len(members)

    def zscore(self, key, member):
        self._maybe_raise("zscore")
        return 1.0

    def zrank(self, key, member):
        self._maybe_raise("zrank")
        return 0

    def zrevrank(self, key, member):
        self._maybe_raise("zrevrank")
        return 0

    def zrange(self, key, start, stop, withscores=False):
        self._maybe_raise("zrange")
        return [("a", 1.0)] if withscores else ["a"]

    def zrevrange(self, key, start, stop, withscores=False):
        self._maybe_raise("zrevrange")
        return [("a", 1.0)] if withscores else ["a"]

    def zrangebyscore(self, key, min_score, max_score, **kwargs):
        self._maybe_raise("zrangebyscore")
        return [("a", 1.0)] if kwargs.get("withscores") else ["a"]

    def zcard(self, key):
        self._maybe_raise("zcard")
        return 1

    def zcount(self, key, min_score, max_score):
        self._maybe_raise("zcount")
        return 1

    def zincrby(self, key, increment, member):
        self._maybe_raise("zincrby")
        return increment

    def zpopmin(self, key, count=1):
        self._maybe_raise("zpopmin")
        return [("a", 1.0)]

    def zpopmax(self, key, count=1):
        self._maybe_raise("zpopmax")
        return [("a", 1.0)]

    def memory_usage(self, key):
        self._maybe_raise("memory_usage")
        return 2048

    def object(self, subcmd, key):
        self._maybe_raise("object")
        return 10

    def execute_command(self, command, *args):
        self._maybe_raise("execute_command")
        command = str(command).upper()
        if command == "EXGET":
            return ["value", 1]
        if command == "EXCAS":
            return ["OK", "", 2]
        if command == "EXCAD":
            return 1
        if command == "EXHMGET":
            return ["v1", "v2"]
        if command == "EXHGETALL":
            return ["f1", "v1", "f2", "v2"]
        if command in {"EXHKEYS", "EXHVALS"}:
            return ["v1", "v2"]
        if command == "EXHINCRBYFLOAT":
            return 1.0
        return 1

    def close(self):
        return True

    def _maybe_raise(self, name):
        if self.raise_on == name:
            raise RuntimeError(f"forced failure: {name}")
