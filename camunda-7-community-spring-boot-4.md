# Does Camunda 7.24 Community Edition work with Spring Boot 4.2?

**Mostly yes, but it isn't supported.** The 7.24.0 engine, job executor and web app start and run on Spring Boot 4.0.10, 4.1.3 and 4.2.1. The REST starter crashes at startup, and the workaround below fixes that.

Tested on December 30, 2026 with Java 21 and an in-memory H2 database.

| Camunda 7.24.0 part | Spring Boot 4.0.10 | 4.1.3 | 4.2.1 | What we checked |
|---|---|---|---|---|
| `camunda-bpm-spring-boot-starter` | Runs | Runs | Runs | The job executor runs an async service task |
| The same, in an app with Spring Data JPA | Runs | Runs | Runs | Same task |
| `camunda-bpm-spring-boot-starter-webapp` | Runs | Runs | Runs | The start page and the web app's own API answer |
| `camunda-bpm-spring-boot-starter-rest` | Crashes | Crashes | Crashes | `/engine-rest` |
| `camunda-bpm-spring-boot-starter-rest` with the workaround | Runs | Runs | Runs | List process definitions, start a process with a variable |

## The error

```
java.lang.ClassNotFoundException: org.springframework.boot.autoconfigure.web.servlet.JerseyApplicationPath
```

In Spring Boot 4 that class is in `org.springframework.boot.jersey.autoconfigure`. Camunda's REST auto-configuration in 7.24.0 still asks for the old location.

## The workaround

Switch off the auto-configuration that fails:

```properties
spring.autoconfigure.exclude=org.camunda.bpm.spring.boot.starter.rest.CamundaBpmRestJerseyAutoConfiguration
```

Then register Camunda's own REST configuration yourself:

```java
import org.camunda.bpm.spring.boot.starter.rest.CamundaJerseyResourceConfig;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;

@Configuration
class CamundaRestConfig {
    @Bean
    CamundaJerseyResourceConfig camundaRest() {
        return new CamundaJerseyResourceConfig();
    }
}
```

Camunda's REST API has no login by default, so protect `/engine-rest` as you did before.

## Should you run this in production?

Treat it as temporary. The last Community Edition release on Maven Central is 7.24.0 from October 2025, and an answer on Camunda's forum says there will be no Spring Boot 4 update for it. The paid Enterprise Edition has the support: Spring Boot 4.0 since patch 7.24.6, 4.1 since patch 7.24.16, and 4.2 planned for April 2027.

If you want to stay on this engine without a contract, look at the two open-source forks. Operaton 2.0 (March 2026) moved to Spring Boot 4.0 and says it's API-compatible with Camunda 7.24. CIB seven 3.0 supports Spring Boot 4.1. Its docs say 4.2 isn't supported yet and is planned for 3.1. We didn't test either fork for this page.

## What we didn't test

Other databases, Spring Security, clustering, long-running processes, external tasks, Spin and Connect, and your own plugins. A small test that passes doesn't prove that everything works.

**Run it yourself:** the `camunda7-*` cases in [`lab`](lab).

**Sources:** [Camunda support announcements](https://docs.camunda.org/enterprise/announcement/), [Camunda forum: Camunda 7 and Spring Boot 4](https://forum.camunda.io/t/camunda-7-and-spring-boot-4/67071), [CIB seven version table](https://docs.cibseven.org/manual/latest/user-guide/spring-boot-integration/version-compatibility/), [Operaton 2.0 release](https://operaton.org/2026/03/20/operaton-2-0-released/). Read December 30, 2026.
