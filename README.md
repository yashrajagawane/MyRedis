# MyRedis

<p align="center">
  <strong>A Redis-inspired in-memory database, built from the wire up in Java 21.</strong><br>
  A compact systems project exploring protocols, concurrency, data structures, and durability.
</p>

<p align="center">
  <a href="https://github.com/yashrajagawane/MyRedis/actions/workflows/ci.yml"><img src="https://github.com/yashrajagawane/MyRedis/actions/workflows/ci.yml/badge.svg" alt="CI status"></a>
  <img src="https://img.shields.io/badge/Java-21-ED8B00?logo=openjdk&logoColor=white" alt="Java 21">
  <img src="https://img.shields.io/badge/Protocol-RESP2-4169E1" alt="RESP2 protocol subset">
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-2ea44f.svg" alt="MIT license"></a>
</p>

<p align="center">
  <a href="#why-myredis">Overview</a> ·
  <a href="#capabilities">Capabilities</a> ·
  <a href="#quick-start">Quick start</a> ·
  <a href="#architecture">Architecture</a> ·
  <a href="#configuration">Configuration</a> ·
  <a href="#compatibility-and-security">Compatibility & security</a>
</p>

---

## Why MyRedis

MyRedis is a small, readable server for exploring the ideas behind an
in-memory data store. It implements its own TCP server and RESP2 command path,
then connects that path to typed storage, expiration, persistence, and runtime
diagnostics. Redis itself is not a runtime dependency; neither are Jedis,
Lettuce, Spring Boot, or another Redis implementation.

The project is intended for learning, local development, demonstrations, and
controlled experiments. It is **not a drop-in replacement for Redis** and
does not claim complete Redis compatibility or production-grade hardening.

## Capabilities

| Area | What you can explore |
| --- | --- |
| **Networking** | Custom blocking TCP server, Java 21 virtual-thread client handling, connection limits, and idle timeouts |
| **Protocol** | RESP2 command arrays and a simple line-based interface, with bounded request sizes |
| **Data** | Strings, lists, sets, hashes, sorted sets, and signed 64-bit counters |
| **Expiration** | `EXPIRE`, `PEXPIRE`, `TTL`, and `PERSIST`, with lazy checks and scheduled cleanup |
| **Durability** | Append-only file (AOF), configurable fsync policy, atomic snapshots, and snapshot-plus-AOF recovery |
| **Coordination** | Per-connection `MULTI`/`EXEC`/`DISCARD` command queues and bounded-queue Pub/Sub |
| **Operations** | Optional password authentication, per-client rate limiting, `INFO` metrics, structured logs, Docker, and CI |
| **Learning tools** | Focused documentation, automated tests, and separate JMH benchmark sources |

## Command surface

The command set is intentionally focused. Follow the linked reference for
syntax, return values, and edge cases.

| Category | Commands |
| --- | --- |
| Server | `PING`, `QUIT`, `INFO`, `AUTH` |
| Transactions | `MULTI`, `EXEC`, `DISCARD` |
| Pub/Sub | `SUBSCRIBE`, `UNSUBSCRIBE`, `PUBLISH` |
| Strings | `SET`, `GET`, `DEL`, `EXISTS` |
| Counters | `INCR`, `DECR`, `INCRBY` |
| Lists | `LPUSH`, `RPUSH`, `LPOP`, `RPOP`, `LRANGE`, `LLEN` |
| Sets | `SADD`, `SREM`, `SMEMBERS`, `SISMEMBER`, `SCARD` |
| Hashes | `HSET`, `HGET`, `HDEL`, `HGETALL`, `HEXISTS` |
| Sorted sets | `ZADD`, `ZRANGE`, `ZSCORE`, `ZREM`, `ZRANK` |
| Expiration | `EXPIRE`, `PEXPIRE`, `TTL`, `PERSIST` |

See the full [command reference](COMMANDS.md) and the
[compatibility guide](docs/compatibility.md).

## A quick look

The looping terminal animation walks through a sample session with strings,
counters, lists, and expiration commands. The animation is stored in this
repository, so the README does not rely on an external image host.

<p align="center">
  <img src="docs/assets/myredis-terminal-demo.gif" alt="Animated terminal session showing PING, SET, GET, INCR, LPUSH, and LRANGE commands against MyRedis" width="920">
</p>

## Quick start

### Prerequisites

- Java 21
- Maven 3.9 or newer
- Optional: [`redis-cli`](https://redis.io/docs/latest/develop/tools/cli/) for RESP2 checks
- Optional: Docker for a containerized run

Build the executable JAR:

```bash
mvn package
```

Start the server with its defaults:

```bash
java -jar target/myredis-0.1.0-SNAPSHOT.jar
```

MyRedis listens on `127.0.0.1:6379` by default. AOF and snapshot files are
written under `data/`.

### Connect and try it

With Redis CLI:

```bash
redis-cli -h 127.0.0.1 -p 6379
```

Then run a short session:

```text
127.0.0.1:6379> SET user:1 Yashraj EX 3600
OK
127.0.0.1:6379> GET user:1
"Yashraj"
127.0.0.1:6379> INCR visits
(integer) 1
127.0.0.1:6379> LPUSH languages Java Rust Go
(integer) 3
127.0.0.1:6379> LRANGE languages 0 -1
1) "Go"
2) "Rust"
3) "Java"
127.0.0.1:6379> TTL user:1
(integer) 3599
```

For a quick manual check, connect with any TCP client and send one
whitespace-separated command per line:

```text
PING
SET greeting hello
GET greeting
```

This plain-text format splits arguments on whitespace. Use RESP2 bulk strings
when values need to contain spaces or other special characters.

## Architecture

The server keeps the network, protocol, command, storage, and persistence
boundaries separate:

```mermaid
flowchart LR
    Client[RESP2 client or TCP terminal] --> Socket[TCP listener]
    Socket --> Handler[Virtual-thread client handler]
    Handler --> Protocol[RESP2 decoder and encoder]
    Protocol --> Commands[Command parser and registry]
    Commands --> Storage[Typed in-memory storage]
    Commands --> Expiry[Expiration manager]
    Commands --> Persistence[Persistence manager]
    Commands --> Metrics[Runtime metrics]
    Expiry --> Scheduler[Active cleanup scheduler]
    Persistence --> AOF[AOF writer and replayer]
    Persistence --> Snapshot[Snapshot writer and loader]
    AOF --> Disk[(Persistence files)]
    Snapshot --> Disk
```

The request path is:

```text
socket → decode → parse → execute → storage / expiry / persistence → encode
```

For the code-level boundaries and concurrency notes, see
[architecture](docs/architecture.md), [networking](docs/networking.md), and
[concurrency](docs/concurrency.md).

## Code map

These files are useful starting points when following a request through the
implementation:

| Start here | Responsibility |
| --- | --- |
| [`MyRedisApplication`](src/main/java/com/myredis/MyRedisApplication.java) | Loads configuration, builds shared services, recovers persisted data, and starts the listener |
| [`MyRedisServer`](src/main/java/com/myredis/server/MyRedisServer.java) and [`ClientHandler`](src/main/java/com/myredis/server/ClientHandler.java) | Accepts connections and manages each client's protocol and connection-scoped features |
| [`RespDecoder`](src/main/java/com/myredis/protocol/RespDecoder.java) and [`RespEncoder`](src/main/java/com/myredis/protocol/RespEncoder.java) | Converts between TCP bytes and the supported RESP2 command and response forms |
| [`CommandParser`](src/main/java/com/myredis/command/CommandParser.java) and [`CommandRegistry`](src/main/java/com/myredis/command/CommandRegistry.java) | Resolves command names and coordinates command execution |
| [`InMemoryStorageEngine`](src/main/java/com/myredis/storage/InMemoryStorageEngine.java) | Stores typed values and handles per-key operations |
| [`ExpirationManager`](src/main/java/com/myredis/expiration/ExpirationManager.java) and [`ExpirationScheduler`](src/main/java/com/myredis/expiration/ExpirationScheduler.java) | Tracks TTL metadata and cleans expired keys |
| [`PersistenceManager`](src/main/java/com/myredis/persistence/PersistenceManager.java) | Orders AOF writes, snapshots, recovery, and shutdown |

## Data model and behavior

| Type | Internal representation | Typical use |
| --- | --- | --- |
| String | Java `String` | Text, tokens, and counter values |
| List | `Deque<String>` | Ordered work queues |
| Set | `Set<String>` | Unique membership |
| Hash | `Map<String, String>` | Records with named fields |
| Sorted set | Score map plus ordered entries | Rankings and priority queues |

The keyspace uses a concurrent map. Collection values are updated through
focused storage operations, and compound collection operations synchronize on
the value. Sorted-set order is deterministic by score and then member name.
Counter updates are atomic per key, preserve an existing TTL, and reject
invalid integers and signed 64-bit overflow.

Expiration timestamps are tracked separately from values. Reads and writes
perform lazy expiration checks, while a scheduler removes expired keys that
have not been accessed. See the [storage](docs/storage-engine.md) and
[expiration](docs/expiration.md) guides for details.

## Persistence and recovery

Persistence is enabled by default. Successful mutating commands are appended
to the AOF. Periodic and shutdown snapshots write a replayable keyspace
baseline and the corresponding AOF byte offset.

On startup, MyRedis loads the snapshot and replays the AOF tail after that
offset. Snapshot replacement uses a temporary file and an atomic move where
the filesystem supports it. An incomplete final AOF record is truncated during
recovery; malformed records earlier in the file fail recovery.

| Fsync policy | Behavior |
| --- | --- |
| `ALWAYS` | Force the AOF channel after each append |
| `EVERY_SECOND` | Flush and force on a scheduled one-second interval |
| `NEVER` | Flush buffered output without forcing each append |

These mechanisms are single-process persistence, not replication or backup.
Read [persistence and recovery](docs/persistence.md) for guarantees and
operational limitations.

## Configuration

Configuration is applied in this order:

```text
built-in defaults → config file → MYREDIS_* environment → CLI options
```

Use the checked-in [myredis.conf](myredis.conf), or pass a custom file with
`--config <path>`. Common settings are shown below; the
[configuration guide](docs/configuration.md) lists every environment variable.

| Setting | Default | Purpose |
| --- | --- | --- |
| `host` | `127.0.0.1` | Bind address |
| `port` | `6379` | TCP port; `0` chooses an ephemeral port |
| `aof.enabled` | `true` | Enable AOF and snapshots |
| `aof.fsync` | `ALWAYS` | `ALWAYS`, `EVERY_SECOND`, or `NEVER` |
| `snapshot.interval.seconds` | `60` | Periodic snapshot interval; `0` disables periodic snapshots |
| `limits.max.value.bytes` | `16777216` | Maximum RESP bulk or plain-text command size |
| `limits.max.array.elements` | `1024` | Maximum RESP command-array length |
| `limits.max.connections` | `10000` | Maximum concurrent client connections |
| `auth.password` | empty | Optional shared password; empty disables authentication |
| `limits.client.idle.timeout.seconds` | `0` | Idle timeout; `0` disables it |
| `limits.max.commands.per.second` | `0` | Per-client rate limit; `0` disables it |

Example override:

```bash
java -jar target/myredis-0.1.0-SNAPSHOT.jar --port 6380 --aof-fsync EVERY_SECOND
```

## Run with Docker

Build the image and start a container with a named data volume:

```bash
docker build -t myredis .
docker volume create myredis-data
docker run --rm --name myredis \
  -p 6379:6379 \
  -v myredis-data:/app/data \
  myredis
```

Connect from the host with `redis-cli -p 6379`. To enable the optional
password, set `MYREDIS_AUTH_PASSWORD` on the container and authenticate with
`redis-cli -p 6379 -a <password>`.

The image runs as the non-root `myredis` user, declares `/app/data` as its
persistence volume, includes a health check, and handles SIGTERM. Its
container-specific configuration binds to `0.0.0.0` so published ports are
reachable. Apply network controls before exposing the container beyond a
trusted environment; see [security guidance](docs/security.md).

## Build and verification

Run the automated test suite and package the executable JAR:

```bash
mvn test
mvn package
```

Compile the separate JMH benchmark sources when needed:

```bash
mvn test-compile
```

Tests cover storage types, expiration, protocol framing and malformed input,
transactions, Pub/Sub, connection limits, persistence recovery, configuration,
and shutdown behavior. The GitHub Actions workflow also builds the Docker image
and runs container health and persistence smoke checks. Benchmark sources and
methodology are documented in [benchmarking](docs/benchmarking.md).

## Compatibility and security

MyRedis supports a tested subset of RESP2 and Redis-style commands. It handles
command arrays of bulk strings, nulls, arrays, errors, pipelined requests, and
partial TCP reads. Compatibility is command-by-command; check the
[compatibility matrix](docs/compatibility.md) before relying on Redis-specific
behavior.

The default local configuration binds to loopback. Docker uses a separate
configuration that binds to `0.0.0.0` for published ports. Optional password
authentication is disabled by default and sends credentials without TLS.
MyRedis has no TLS, ACLs, replication, clustering, encrypted persistence,
memory quota, or eviction policy. Use trusted networks and firewall rules;
this project is not hardened as a public internet-facing service. See
[security boundaries](docs/security.md).

## Current scope

MyRedis is a single-process, in-memory store with optional local persistence.
Its transaction queue executes commands in order but does not provide rollback.
Pub/Sub uses bounded subscriber queues, so a slow subscriber may miss messages.
These limits are intentional and are useful context for experiments and
contributions.

## Project layout

```text
src/main/java/com/myredis/
├── command/        Command definitions, parser, and registry
├── config/         Defaults, file/env/CLI loading, and validation
├── expiration/     TTL bookkeeping and active cleanup
├── observability/  Process-local metrics exposed by INFO
├── persistence/    AOF, snapshots, and recovery
├── protocol/       RESP2 decoder, encoder, and limits
├── server/         TCP lifecycle, client handling, Pub/Sub, connections
└── storage/        Concurrent typed in-memory keyspace
src/test/java/      Unit, integration, persistence, load, and benchmark sources
docs/               Architecture, operations, protocol, and design guides
```

Useful references: [command reference](COMMANDS.md) ·
[architecture](docs/architecture.md) · [configuration](docs/configuration.md) ·
[testing](docs/testing.md) · [design decisions](docs/design-decisions.md).

## Contributing

Keep changes aligned with the boundaries between networking, protocol,
commands, storage, expiration, persistence, and observability. For behavior
changes, include focused tests and update the relevant documentation. Run
`mvn test` before proposing a change.

## License

MyRedis is released under the [MIT License](LICENSE).
