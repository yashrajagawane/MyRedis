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

