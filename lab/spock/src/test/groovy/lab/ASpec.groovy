package lab
import org.springframework.boot.test.context.SpringBootTest
import org.springframework.beans.factory.annotation.Autowired
import org.spockframework.spring.SpringBean
import spock.lang.Specification
@SpringBootTest(classes=App) class ASpec extends Specification { @SpringBean App.A a = Mock() ; @Autowired App.B b
 def "mock is injected"(){ given: a.a() >> "mock"; expect: b.b()=="mock" } }
