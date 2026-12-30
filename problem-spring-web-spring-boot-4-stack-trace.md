# Why does Zalando problem-spring-web return a stack trace after upgrading to Spring Boot 4?

**Because Spring Boot 4 writes JSON with Jackson 3, and `ProblemModule` is for Jackson 2.** Jackson 3 never sees the module, so it writes every property of the exception, including `stackTrace`, `cause` and `message`. Check your error responses before you ship the upgrade.

Tested on December 30, 2026 with problem-spring-web 0.29.1 and Java 21.

| Setup | Spring Boot 3.5.16 | 4.0.10 | 4.1.3 | 4.2.1 |
|---|---|---|---|---|
| Own `ProblemHandling` advice and a `ProblemModule` bean | Clean | **Leaks** | **Leaks** | **Leaks** |
| Own `ProblemHandling` advice, no module | **Leaks** | **Leaks** | **Leaks** | **Leaks** |
| Only `problem-spring-web-starter` | Works | Plain error 500 | Plain error 500 | Plain error 500 |
| Own advice and the serializer below | Not applicable | Clean | Clean | Clean |
| Own advice and Jackson 2 kept as the JSON mapper | Not applicable | Clean | Clean | Clean |

A leaking response starts like this:

```
{"cause":null,"detail":"dup","instance":null,"localizedMessage":"Conflict: dup","message":"Conflict: dup","parameters":{},"stackTrace":[{"classLoaderName":"app","className":"org.zalando.problem.ProblemBuilder", ...
```

## Fix 1: a small Jackson 3 serializer

```java
import org.springframework.boot.jackson.JacksonComponent;
import org.zalando.problem.ThrowableProblem;
import tools.jackson.core.JsonGenerator;
import tools.jackson.databind.SerializationContext;
import tools.jackson.databind.ValueSerializer;

@JacksonComponent
class ProblemJson extends ValueSerializer<ThrowableProblem> {
    @Override
    public Class<ThrowableProblem> handledType() { return ThrowableProblem.class; }

    @Override
    public void serialize(ThrowableProblem p, JsonGenerator g, SerializationContext c) {
        g.writeStartObject();
        if (!"about:blank".equals(p.getType().toString())) g.writeStringProperty("type", p.getType().toString());
        if (p.getTitle() != null) g.writeStringProperty("title", p.getTitle());
        if (p.getStatus() != null) g.writeNumberProperty("status", p.getStatus().getStatusCode());
        if (p.getDetail() != null) g.writeStringProperty("detail", p.getDetail());
        if (p.getInstance() != null) g.writeStringProperty("instance", p.getInstance().toString());
        p.getParameters().forEach((k, v) -> { g.writeName(k); c.writeValue(g, v); });
        g.writeEndObject();
    }
}
```

Put it in a package that your app scans. A problem with one custom field, `orderId`, then comes out like this:

```json
{"title":"Conflict","status":409,"detail":"dup","orderId":7}
```

It doesn't write a problem's `cause`.

## Fix 2: keep Jackson 2 for now

Keep your `ProblemModule` bean, add `org.springframework.boot:spring-boot-jackson2`, and set:

```properties
spring.http.converters.preferred-json-mapper=jackson2
```

Spring Boot's migration guide calls this module a stop-gap. It's deprecated and will be removed, so treat it as temporary.

## Does the library support Spring Boot 4?

Version 0.29.1 doesn't, in our tests. The request has been open since February 19, 2026. If you only need standard problem responses, Spring has its own `ProblemDetail`, which needs no extra library.

## What we didn't test

The Spring Security part of the library, WebFlux, and validation errors (`ConstraintViolationProblem`).

**Run it yourself:** the `problem-spring-web-*` cases in [`lab`](lab).

**Sources:** [problem-spring-web issue 989](https://github.com/zalando/problem-spring-web/issues/989), [Spring Boot 4.0 migration guide](https://github.com/spring-projects/spring-boot/wiki/Spring-Boot-4.0-Migration-Guide). Read December 30, 2026.
