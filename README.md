# Spring Boot 4 library checks

Small, repeatable tests that show whether a library really runs on Spring Boot 4, including libraries with no official Spring Boot 4 release. Every result comes from an app that was built, started and used once, with the date and versions beside it.

- [Does Camunda 7.24 Community Edition work with Spring Boot 4.2?](camunda-7-community-spring-boot-4.md)
- [Why does Zalando problem-spring-web return a stack trace after upgrading to Spring Boot 4?](problem-spring-web-spring-boot-4-stack-trace.md)
- [Which jasypt-spring-boot version works with Spring Boot 4.2, and can I keep 3.0.5?](jasypt-spring-boot-4-2.md)
- [Which library version do I need for Spring Boot 4.2, and which ones fail without an error?](which-library-version-for-spring-boot-4-2.md)

**Where the tables come from:** the result files in [`lab/results`](lab/results).

**Reading the results:** `PASS` means that the app started and the feature worked, `STARTFAIL` that the app didn't start, and `CHECKFAIL` that it started but the feature didn't work. The first error is recorded beside each one.

**Limits:** a passing check means that one feature worked in a small app. It isn't proof that the maker supports it. This project isn't affiliated with any of the makers named here.

## Run it yourself

You need Python 3, Maven and Java 21.

```
cd lab
python3 lab.py 4.2.1
```

Add case names after the version to run only some of them, for example `python3 lab.py 4.2.1 camunda7-rest jasypt-3.0.5`. The cases are in `lab/cases.json`. The Spock check is a normal Maven project: run `mvn test` in `lab/spock`.

## Found a mistake, or need another library checked?

Open an issue with the library, its version and your Spring Boot version.
