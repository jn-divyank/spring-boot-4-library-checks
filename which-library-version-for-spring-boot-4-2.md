# Which library version do I need for Spring Boot 4.2, and which ones fail without an error?

**We started each of these libraries on Spring Boot 4.2.1 and used it once.** Seven setups started and then didn't do their job. Six of those logged no warning or error at startup, so check them first.

Tested on December 30, 2026 with Java 21. "Works" means the app started and the one feature in the last column worked. It doesn't mean that the maker supports it.

## They start, then don't do their job

| What you have | What happens on 4.2.1 | What worked |
|---|---|---|
| Only `flyway-core` | Migrations never run | `spring-boot-starter-flyway` |
| Only `liquibase-core` | Changesets never run | `spring-boot-starter-liquibase` |
| `resilience4j-spring-boot4` 2.4.0 without AspectJ | `@CircuitBreaker` is ignored, no fallback | Add `spring-boot-starter-aspectj` |
| `p6spy-spring-boot-starter` 1.12.1 | P6Spy isn't wired in, the plain connection pool is used | 2.1.0 |
| `mybatis-spring-boot-starter` 3.0.5 | No mapper beans, so an app that injects one fails | 4.0.1 or 4.1.0 |
| `mybatis-plus-spring-boot3-starter` 3.5.19 | No mapper beans | `mybatis-plus-spring-boot4-starter` 3.5.19 |
| `problem-spring-web-starter` 0.29.1 | Plain error 500, after two startup warnings | See the [stack trace page](problem-spring-web-spring-boot-4-stack-trace.md) |

## They crash at startup

| What you have | What worked |
|---|---|
| `springdoc-openapi-starter-webmvc-ui` 2.8.17 | 3.3.1 (springdoc lists 3.2.1 to 3.3.x for Spring Boot 4.2) |
| `resilience4j-spring-boot3` 2.4.0 | `resilience4j-spring-boot4` 2.4.0 with `spring-boot-starter-aspectj` |
| `jasypt-spring-boot-starter` 4.0.4 | See the [jasypt page](jasypt-spring-boot-4-2.md) |
| `logbook-spring-boot-starter` 3.12.2 | 4.2.0, or add `spring-boot-jackson2` for now |
| `druid-spring-boot-3-starter` 1.2.28 | `druid-spring-boot-4-starter` 1.2.28 |
| `sa-token-spring-boot3-starter` 1.46.0 | `sa-token-spring-boot4-starter` 1.46.0 |
| `knife4j-openapi3-jakarta-spring-boot-starter` 5.0.0 | `knife4j-openapi3-boot4-spring-boot-starter` 5.0.0 |
| Spring Cloud 2025.1.2 (tested with OpenFeign) | 2026.0.1 |
| `camunda-bpm-spring-boot-starter-rest` 7.24.0 | See the [Camunda page](camunda-7-community-spring-boot-4.md) |
| `graphql-spring-boot-starter` 15.1.0 (kickstart) | Nothing we tried. Our small app also failed on 3.5.16 |

## They work

| Library | Version | What we checked |
|---|---|---|
| ShedLock | 7.13.0 | `@SchedulerLock` writes its row |
| Togglz | 4.6.5 | A feature reads as active |
| PageHelper | 4.1.1 | A query is limited to one row |
| Shiro | 3.0.2 | The app starts with the web filter |
| Flowable | 8.0.0 | The engine starts |
| JobRunr (`spring-boot-4` starter) | 9.1.1 | A job is queued |
| Spring Boot Admin | 4.2.0 | The instance list answers |
| Axon Framework | 4.13.2 | A command is handled, without Axon Server |
| Temporal | 1.42.0 | The client starts against the in-memory server |
| Spock (`spock-spring`) | 2.5-groovy-5.0 | `@SpringBean` replaces a bean in `@SpringBootTest` |
| gRPC starter (`net.devh`) | 3.1.0.RELEASE | A service of our own answers, also with web, actuator and security |

The last `net.devh` release is from April 2024. Spring Boot 4.2 lists its own `spring-boot-starter-grpc-server`, which we haven't tested.

**Run it yourself:** each row is one or more cases in [`lab`](lab).

**Sources:** [springdoc version table](https://springdoc.org/faq.html), [Spring Boot 4.0 migration guide](https://github.com/spring-projects/spring-boot/wiki/Spring-Boot-4.0-Migration-Guide), and Maven Central for versions and dates. Read December 30, 2026.
