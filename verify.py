from pathlib import Path
from tempfile import TemporaryDirectory
import subprocess, os
root=Path(__file__).resolve().parent
html=(root/'index.html').read_text(encoding='utf8')
assert html.count('<script>')==1
harness="""<script>
const check=(b,s)=>{if(!b)throw new Error(s)};
function trial(){
 change('running',true);cancelAnimationFrame(raf);
 const advance=t=>{for(let i=0;i<t;i++){tick(last+100);cancelAnimationFrame(raf)}};
 const hit=id=>{$(id).click();cancelAnimationFrame(raf)};
 check(n===0&&$('percent').textContent==='0%','zero');
 advance(4);
 const needle=()=>$('scanner').getAttribute('transform');
 const midpoint=needle(); hit('primary');
 check(needle()===midpoint && n===0,'mid-unit pause');
 hit('primary'); advance(44);check(n===6&&$('step').textContent==='02 / 03','stage 2');
 hit('primary');check(mode==='paused'&&$('fault').disabled,'pause');
 hit('primary');advance(32);check(n===10,'resume');
 check($('percent').textContent==='41%' && $('arc').getAttribute('stroke-dasharray')==='10 24','arc');
 check([...document.querySelectorAll('li span')].map(x=>x.textContent).join('|')==='06 / 06|04 / 12|00 / 06','counters');
 check(tickMarks.filter(e=>e.getAttribute('stroke')==='currentColor').length===10,'ticks');
 hit('fault');check(mode==='failed'&&n===10,'fault');
 check($('title').textContent.includes('11 份核验失败') && document.activeElement===$('primary'),'next');
 hit('primary');advance(8);check(n===11,'retry once');advance(56);check(n===18&&$('percent').textContent==='75%','stage 3');
 advance(48);check(n===24&&mode==='complete'&&$('meter').getAttribute('aria-valuenow')==='24','finish');
 hit('primary');check(mode==='running'&&n===0,'restart');
 advance(81);if(!$('motion').checked)hit('motion');
 draw();check($('leaf').getAttribute('transform')==='translate(0 0)','reduce');
 check(document.documentElement.scrollWidth<=window.innerWidth,'overflow');
 hit('reset');check(n===0&&mode==='running','reset');
 advance(80);cancelAnimationFrame(raf);
}
try{trial();document.documentElement.dataset.result="PASS"}catch(e){document.documentElement.dataset.result="FAIL-"+e.message}
</script>"""
with TemporaryDirectory() as tmp:
    p=Path(tmp)/'demo.html'
    p.write_text(html.replace('</html>',harness+'</html>'),encoding='utf8')
    for w,h in ((1366,930),(761,940),(760,940),(390,965),(320,980)):
        img=Path(tmp)/'view.png'
        proc=subprocess.run([os.path.join(os.environ['ProgramFiles'],'Google','Chrome','Application','chrome.exe'),
            '--headless','--disable-extensions','--no-first-run','--disable-background-networking','--disable-sync',
            '--disable-component-update','--no-default-browser-check','--disable-default-apps',
            '--user-data-dir='+str(Path(tmp)/'fresh'),'--window-size='+str(w)+','+str(h),'--dump-dom',
            '--screenshot='+str(img),p.as_uri()],capture_output=True,timeout=25)
        dom=proc.stdout.decode('utf8','replace')
        result = 'data-result="PASS"' in dom
        print(w, 'PASS' if result else 'FAIL')
        if not result: print(dom[:140])
        assert proc.returncode == 0 and img.is_file()
        if 'data-result="PASS"' not in dom:raise RuntimeError('functional check failed')
