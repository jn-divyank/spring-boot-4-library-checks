package lab; import org.springframework.boot.autoconfigure.*; import org.springframework.stereotype.*;
@SpringBootApplication public class App { @Component public static class A { public String a(){return "real";} } @Component public static class B { final A a; public B(A a){this.a=a;} public String b(){return a.a();} } }
