# Which jasypt-spring-boot version works with Spring Boot 4.2, and can I keep 3.0.5?

**3.0.5 still starts and decrypts on Spring Boot 4.2.1. 4.0.4 doesn't start.** Versions 6.2.1 and 7.0.0 start, but they can't read values that 3.x encrypted until you set the old defaults. An app that uses such a value stops at startup.

Tested on December 30, 2026 with Java 21. The test value was encrypted by 3.0.5 with its default settings, then read through `@Value` and `@ConfigurationProperties`.

| `jasypt-spring-boot-starter` | Spring Boot 4.1.3 | 4.2.1 |
|---|---|---|
| 3.0.5 | Works | Works |
| 4.0.4 | Works | **Crashes at startup** |
| 6.2.1, no extra settings | **Can't decrypt 3.x values** | **Can't decrypt 3.x values** |
| 6.2.1 with `jasypt.encryptor.key-obtention-iterations=1000` | Works | Works |
| 7.0.0, no extra settings | **Can't decrypt 3.x values** | **Can't decrypt 3.x values** |
| 7.0.0 with the two settings below | Works | Works |

## The 4.0.4 crash

```
java.lang.ClassNotFoundException: org.springframework.boot.env.EnvironmentPostProcessor
```

That class is still in Spring Boot 4.0.10 and 4.1.3. It isn't in 4.2.1.

## Moving to 7.0.0 without re-encrypting on the same day

```properties
jasypt.encryptor.algorithm=PBEWITHHMACSHA512ANDAES_256
jasypt.encryptor.key-obtention-iterations=1000
```

These are the 3.x defaults, so values encrypted with the 3.x default settings keep working. If you changed the algorithm or the iterations, use your own values. Plan to re-encrypt with the 7.0 default: with these settings the library logs a warning that this is a legacy, unauthenticated mode.

## Should you stay on 3.0.5?

Only for a while. It's a release from December 2022, made long before Spring Boot 4. A low-severity flaw, CVE-2026-9370, is listed for versions up to 3.0.5 and 4.0.4. It concerns a predictable salt in the GCM setup, so check whether you use that mode.

## What we didn't test

A custom `jasyptStringEncryptor` bean, asymmetric keys, GCM mode, Spring Cloud Config, and the Maven plugin.

**Run it yourself:** the `jasypt-*` cases in [`lab`](lab).

**Sources:** [CVE-2026-9370 on OSV](https://osv.dev/vulnerability/CVE-2026-9370), and Maven Central for versions and dates. Read December 30, 2026.
