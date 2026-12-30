#!/usr/bin/env python3
"""Builds one tiny Spring Boot app per case, starts it and uses the library once.
usage: python3 lab.py <Spring Boot version> [case ...]
Needs Maven and Java 21. The cases are in cases.json, the results go to results/<version>.json,
and each generated project stays in work/<version>/<case> with its build.log and run.log.
PASS = app started AND the one feature check worked. Anything else is recorded with the first error."""
import sys, os, re, json, subprocess, shutil, concurrent.futures as cf, datetime
HERE = os.path.dirname(os.path.abspath(__file__)); WORK = os.environ.get('LAB_WORK', HERE + '/work')
CASES = json.load(open(HERE + '/cases.json'))
POM = '''<?xml version="1.0"?><project xmlns="http://maven.apache.org/POM/4.0.0"><modelVersion>4.0.0</modelVersion>
<parent><groupId>org.springframework.boot</groupId><artifactId>spring-boot-starter-parent</artifactId><version>{boot}</version><relativePath/></parent>
<groupId>lab</groupId><artifactId>{name}</artifactId><version>1</version><properties><java.version>21</java.version></properties>
<dependencyManagement><dependencies>{boms}</dependencies></dependencyManagement>
<dependencies>{deps}</dependencies>
<build><plugins><plugin><groupId>org.apache.maven.plugins</groupId><artifactId>maven-compiler-plugin</artifactId><configuration><parameters>true</parameters></configuration></plugin>{plugins}</plugins></build></project>'''
APP = '''package lab;
{imports}
import org.springframework.boot.*; import org.springframework.boot.autoconfigure.*; import org.springframework.context.*; import org.springframework.context.annotation.*; import org.springframework.beans.factory.annotation.*; import org.springframework.stereotype.*;
@SpringBootApplication {ann}
public class App {{
 public static void main(String[] a) throws Exception {{
  try {{ ConfigurableApplicationContext ctx = SpringApplication.run(App.class, a);
   try {{ {check} System.out.println("LAB_PASS"); }} catch (Throwable t) {{ System.out.println("LAB_CHECKFAIL "+root(t)); t.printStackTrace(System.out); }}
  }} catch (Throwable t) {{ System.out.println("LAB_STARTFAIL "+root(t)); }}
  Runtime.getRuntime().halt(0); }}
 static String root(Throwable t) {{ while (t.getCause()!=null && t.getCause()!=t) t=t.getCause(); return (t.getClass().getName()+": "+t.getMessage()).replace('\\n',' '); }}
 static String get(ConfigurableApplicationContext c, String p) throws Exception {{ String port=c.getEnvironment().getProperty("local.server.port"); var r=java.net.http.HttpClient.newHttpClient().send(java.net.http.HttpRequest.newBuilder(java.net.URI.create("http://127.0.0.1:"+port+p)).build(), java.net.http.HttpResponse.BodyHandlers.ofString()); return r.statusCode()+" "+r.body(); }}
 static void want(boolean b, String m) {{ if(!b) throw new IllegalStateException("CHECK: "+m); }}
}}
{extra}
'''
def dep(s, tag=''):
    p = s.split(':'); v = f'<version>{p[2]}</version>' if len(p) > 2 and p[2] else ''
    return f'<dependency><groupId>{p[0]}</groupId><artifactId>{p[1]}</artifactId>{v}{tag}</dependency>'
def sh(c, d, t):
    try: r = subprocess.run(c, cwd=d, capture_output=True, text=True, timeout=t); return r.returncode, r.stdout + r.stderr
    except subprocess.TimeoutExpired as e: return -9, 'TIMEOUT ' + ((e.stdout or b'').decode(errors='replace') if isinstance(e.stdout, bytes) else (e.stdout or ''))
def run(boot, name):
    c = CASES[name]; d = f'{WORK}/{boot}/{name}'; shutil.rmtree(d, ignore_errors=True); os.makedirs(d + '/src/main/java/lab'); os.makedirs(d + '/src/main/resources')
    open(d + '/pom.xml', 'w').write(POM.format(boot=boot, name=name, plugins=c.get('plugins', ''), deps=''.join(map(dep, c['deps'])), boms=''.join(dep(b, '<type>pom</type><scope>import</scope>') for b in c.get('boms', []))))
    open(d + '/src/main/java/lab/App.java', 'w').write(APP.format(imports=c.get('imports', ''), ann=c.get('ann', ''), check=c.get('check', ''), extra=c.get('extra', '')))
    open(d + '/src/main/resources/application.properties', 'w').write('server.port=0\n' + c.get('props', ''))
    for f, t in c.get('files', {}).items(): os.makedirs(os.path.dirname(f'{d}/{f}'), exist_ok=True); open(f'{d}/{f}', 'w').write(t)
    res = dict(case=name, boot=boot, deps=c['deps'], boms=c.get('boms', []), checked=c['what'], date=datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%d'))
    rc, out = sh(['mvn', '-q', '-B', '-DskipTests', 'compile', 'dependency:build-classpath', '-Dmdep.outputFile=cp.txt'], d, 400)
    open(d + '/build.log', 'w').write(out)
    if rc: 
        e = [l for l in out.splitlines() if 'ERROR' in l]; return {**res, 'result': 'BUILD_FAIL', 'error': ' | '.join(e[:2])[:600]}
    rc, out = sh(['java', '-cp', 'target/classes:' + open(d + '/cp.txt').read().strip(), 'lab.App'], d, 90)
    open(d + '/run.log', 'w').write(out)
    m = re.search(r'LAB_(PASS|CHECKFAIL|STARTFAIL)(.*)', out)
    return {**res, 'result': m.group(1) if m else 'NO_RESULT', 'error': (m.group(2).strip() if m else out[-400:])[:600]}
if __name__ == '__main__':
    boot, names = sys.argv[1], sys.argv[2:] or list(CASES); os.makedirs(HERE + '/results', exist_ok=True); p = f'{HERE}/results/{boot}.json'
    old = json.load(open(p)) if os.path.exists(p) else {}
    with cf.ThreadPoolExecutor(4) as ex:
        for r in ex.map(lambda n: run(boot, n), names): old[r['case']] = r; print(f"{boot} {r['case']:28} {r['result']:10} {r['error'][:230]}", flush=True)
    json.dump(old, open(p, 'w'), indent=1)
