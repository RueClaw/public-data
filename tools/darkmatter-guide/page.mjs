// Regenerates reviews/darkmatter.html. Optional: the published page is self-contained.
// Run: node tools/darkmatter-guide/page.mjs   (needs the Anatomy kit, see kit.mjs)
// Edit the words and page CSS here, the machine in machine.mjs, the sample data in model.mjs.
import{join}from'node:path';import{fileURLToPath}from'node:url';import{ANATOMY}from'./kit.mjs';
import{svg,css,W,H}from'./machine.mjs';import{figcss}from'./figcss.mjs';import{writeFileSync,readFileSync}from'fs';
const R=fileURLToPath(new URL('../../',import.meta.url)),SHA='23057ce67729a26f6c725f4959376401c206f559';
const shell=readFileSync(R+'skills/review/references/review-page-template.html','utf8');
const src=(p,t)=>`<a href="https://github.com/DecapodLabs/darkmatter/blob/${SHA}/${p}">${t}</a>`;
const revs=[
 ['1000001','5 modules, 5 links','<b class="no">Nothing to prove yet.</b> The gateway module isn’t in the tree, and neither is metrics, so there is no cycle.','0 of 7 · no slot'],
 ['2000002','8 modules, 9 links','<b class="bad">The two imports already point at each other.</b> The sample data leaves its cycle flag off here, and the walkthrough says no cycle exists. The gateway hasn’t arrived.','0 of 7 · no slot'],
 ['3000003','10 modules, 15 links','<b class="no">Observed, not proved.</b> The gateway appears and the cycle flag turns on. The receipt names the next commit, so it says nothing about this one.','0 of 7 · no slot'],
 ['4000004','12 modules, 18 links','<b class="ok">The receipt fits.</b> It passed, and it names this exact commit. It covers the gateway task and doesn’t clear the red cycle.','7 of 7 · seated'],
 ['5000005','12 modules, 18 links','<b class="warn">Stale.</b> Same modules, same links, but the receipt still names 4000004. The sample raises <code>candidate_sha_mismatch</code>.','3 of 7 · too shallow']];
const bench=`<div class="bench" id="machine">
<figure><svg class="machine" viewBox="0 0 ${W} ${H}" aria-label="A steel cabinet holding five upright plates, one per commit. A gantry stands over the lifted plate. Its gauge blade drops into a slot cut in the plate’s top edge, and a dial reads how deep it went. A roller blind can cover the upper rows of the plate.">${svg}</svg></figure>
<div class="controls">
<div class="readout">${revs.map((r,i)=>`<div class="o o${i+1}"><p class="rk"><span>${r[0]}</span><span>dial ${r[3]}</span></p><p>${r[2]}</p></div>`).join('')}
<p class="o oscan"><b class="warn">Blind down: rows above the bar are unread.</b> <span class="after1">You can no longer see whether metrics imports graph. The honest answer is “unknown”, never “independent”.</span></p></div>
<p class="ask">Lift a commit</p>
${revs.map((r,i)=>`<details name="rev" class="rev r${i+1}"><summary><b>${r[0]}</b><span>${r[1]}</span></summary></details>`).join('\n')}
<details class="scan"><summary><b>Cut the scan short</b><span>pull the blind down</span></summary></details>
</div><p class="keys"><span><i class="k-pin"></i>one import</span><span><i class="k-cyc"></i>two modules importing each other</span><span><i class="k-blade"></i>blade: does the receipt fit?</span><span><i class="k-blind"></i>rows the scan never read</span></p></div>`;
const kp=[
['A receipt fits one commit',`A check counts only when the hash it recorded equals the commit you’re viewing. One commit later, it’s stale. ${src('internal/sqliteadapter/capsule_adapter.go#L2308-L2333','Receipt rule')}`,'Rerun checks after every commit you intend to rely on.'],
['A committed record can’t vouch for itself',`The metrics view reads its proof from <code>governance.json</code> inside the commit, and wants that file to name the commit’s own hash. Git computes the hash from the file, so in practice it can’t. ${src('internal/manifold/history_anchor.go#L1683-L1765','Overlay rule')}`,'Read “verified” from Custody and its local receipts. Don’t rely on the metrics count.'],
['A missing link may be an unread file',`Import extraction reads at most 320 files and skips any over 256 KiB. ${src('internal/manifold/components.go#L307-L369','Limits')}`,'Look for the “beyond scan limit” note before you call two modules independent.'],
['Read-only is a flag you pass',`An ordinary launch can enable the agent bridge. <code>--read-only</code> switches it off. ${src('docs/architecture.md','Architecture')}`,'Use the flag until you’ve decided to let agents act.'],
['Young, but its tests pass',`All 670 JavaScript tests and every Go package passed in our offline sandbox. The repository has been public for four days, and its CI doesn’t run those suites. ${src('.github/workflows/decapod-validate.yml','Workflow')}`,'Run the tests yourself when you update.']];
const html=`
<section class="top"><div class="row"><h1>Darkmatter</h1><span class="tag">⚠ Interesting, read-only first</span></div>
<p class="lead">It maps a codebase commit by commit, and keeps what it <em>saw</em> apart from what somebody <em>checked</em>. Try it on read-only, for the evidence model. Don’t hand it agents yet.</p>
${bench}
<p class="note">The plates carry Darkmatter’s own sample project, Observatory Core. Each pin is one import: importer up the side, imported along the bottom, both alphabetical from the lower left. Small squares mark modules that exist at that commit. The blind is our illustration, since the sample is too small to hit the real limit.</p></section>
<section id="key-points"><h2>Key points</h2><div class="kp">${kp.map(([h,p,c])=>`<article class="step"><h3>${h}</h3><p>${p}</p><p class="so">${c}</p></article>`).join('')}</div></section>
<section><h2>One cycle, five commits</h2><p>Darkmatter’s walkthrough says the loop between <code>domain/graph</code> and <code>domain/metrics</code> first appears at 3000003. We ran the sample’s own code and got a different answer: both imports are there one commit earlier, with the flag off.</p>
<table><caption>Output of the sample adapter at 23057ce, with the gateway receipt’s recorded commit applied to each row</caption><thead><tr><th>Commit</th><th>Modules</th><th>Links</th><th>Import each other?</th><th>Cycle flag</th><th>Gateway receipt</th></tr></thead><tbody>
<tr><td>1000001</td><td>5</td><td>5</td><td>No</td><td>Off</td><td>No gateway yet</td></tr>
<tr class="odd"><td>2000002</td><td>8</td><td>9</td><td><b>Yes</b></td><td><b>Off</b></td><td>No gateway yet</td></tr>
<tr><td>3000003</td><td>10</td><td>15</td><td>Yes</td><td>On</td><td>Names another commit</td></tr>
<tr><td>4000004</td><td>12</td><td>18</td><td>Yes</td><td>On</td><td>Fits, passed</td></tr>
<tr><td>5000005</td><td>12</td><td>18</td><td>Yes</td><td>On</td><td>Stale</td></tr></tbody></table>
<p>This is a fault in demo data, not in the analysis of your code. It’s also a good habit in miniature: check the links, not the label. ${src('web/morphogenesis/preview_adapter.js#L139-L187','Sample links')} · ${src('docs/first-investigation.md','Walkthrough')}</p></section>
<section><h2>Where “verified” can’t happen</h2><div class="two"><div><h3>Record inside the commit</h3><ol class="loop"><li>Write the commit’s hash into <code>governance.json</code>.</li><li>Commit the file.</li><li>The file changed, so the hash changed.</li><li>The record now names a commit that isn’t this one.</li></ol><p>The overlay calls that stale, and the metrics view counts the module as observed but unproven. The upstream test passes a made-up hash straight to the helper, so it never meets this case.</p></div>
<div><h3>Record beside the commit</h3><ol class="loop good"><li>Commit the code.</li><li>Run the check.</li><li>Save the result, with the commit’s hash, in the local Decapod database.</li><li>The hash matches until you commit again.</li></ol><p>This is the path Custody uses, and it can work. The cost: that database stays on your machine, so pushing the branch doesn’t share the proof.</p></div></div>
<p class="note">We found this by reading the code, not by reproducing it in a live repository. ${src('internal/manifold/history_anchor.go#L1575','Caller')} · ${src('internal/manifold/metrics.go#L1354-L1369','Buckets')} · ${src('internal/manifold/history_overlay_exact_test.go#L118-L176','Test')}</p></section>
<section><h2>What we checked</h2><table><caption>Darkmatter at 23057ce, one commit after v5.2.10. Checked 2026-12-23 UTC</caption><thead><tr><th>Question</th><th>What we found</th><th>How</th></tr></thead><tbody>
<tr><td>Do its tests pass?</td><td>JavaScript: 670 of 670. Go: every package, after setting Git’s default branch to <code>main</code>, which three tests assume.</td><td>Ran, offline sandbox</td></tr>
<tr><td>Does a cut-short scan say so?</td><td>The dependency view reports it as partial and counts files beyond the limit. The metrics view’s “unknown” bucket misses it as long as one link was found.</td><td>${src('internal/manifold/engine.go#L1796-L1800','Read')} · ${src('internal/manifold/metrics.go#L1371-L1373','Read')}</td></tr>
<tr><td>Which files get read first?</td><td>Manifests and specs, then contracts, then the rest by path, with tests last. In a big repository, late-alphabet folders drop out first.</td><td>${src('internal/manifold/components.go#L767-L778','Read')}</td></tr>
<tr><td>Who can reach it?</td><td>Only your machine by default. Remote view needs its own config, checks identity and refuses changes.</td><td>${src('internal/loopback/request.go','Read')} · ${src('internal/server/remote_view.go','Read')}</td></tr>
<tr><td>Is it offline?</td><td>Local inspection needs no account. The Mac app’s update checks, hosted sync, browser speech and agent providers all use the network.</td><td>${src('README.md','Project’s claim')}</td></tr>
<tr><td>Speed, Mac app, hosted service</td><td>Not tested.</td><td>None</td></tr></tbody></table></section>
<section><h2>Try this first</h2><p>Pick a small repository with nothing sensitive in it. Commit once, then run:</p><pre><code>darkmatter --repo . --read-only</code></pre>
<ol class="plain"><li>Open <b>Matrix</b> and find a pair of modules you know depend on each other.</li><li>Check the scan note. If any files are beyond the limit, treat gaps as unknown.</li><li>Open <b>Custody</b> at the newest commit.</li></ol>
<p><b>Expect</b> the links to appear and nothing to be verified, unless you already use Decapod. That empty result is the tool working. We haven’t run this on a live repository.</p></section>
<section class="end"><h2>Worth a look. Not yet a dependency.</h2><p>Darkmatter asks a better question than most code maps: which commit did that check actually cover? Its answers are careful in Custody and weaker in Metrics. If your need is narrower, use something smaller.</p>
<table><caption>When to choose something else</caption><thead><tr><th>You need</th><th>Use</th></tr></thead><tbody><tr><td>Exact patches and history</td><td><a href="https://git-scm.com/docs/git-log">git log</a></td></tr><tr><td>Rules that fail a build on a bad import, in JavaScript or TypeScript</td><td><a href="https://github.com/sverweij/dependency-cruiser">dependency-cruiser</a></td></tr><tr><td>A film of who changed what</td><td><a href="https://github.com/acaudwell/Gource">Gource</a></td></tr></tbody></table>
<p class="note">Full findings, limits and sources are in the <a href="https://github.com/RueClaw/public-data/blob/main/reviews/darkmatter.md">written review</a>.</p></section>`;
const states=[1,2,3,4,5].map(i=>`.bench:has(.r${i}[open]) .o5{display:none}.bench:has(.r${i}[open]) .o${i}{display:block}.bench .r${i}[open] summary{border-color:var(--accent);background:var(--wash);color:var(--text)}`).join('');
const pageCss=`
section{padding:clamp(36px,5vw,72px) 0;border-bottom:1px solid var(--rule)}
.top{padding-top:26px}.top h1{margin:0;font-size:clamp(44px,6vw,76px)}.top .lead{max-width:62ch;margin-top:14px}
code{font-family:var(--mono);font-size:.88em}pre{background:var(--panel);border:1px solid var(--rule);border-radius:8px;padding:16px 18px;overflow:auto;margin:18px 0}
.bench{display:grid;grid-template-columns:minmax(0,1.5fr) minmax(280px,1fr);gap:28px;align-items:center;margin-top:22px;padding:20px 26px;background:var(--panel);border:1px solid var(--rule);border-radius:14px}
.bench figure{min-width:0}.pl{cursor:pointer}
.bench .keys{grid-column:1/-1;max-width:none;margin:0;color:var(--muted)}.keys{display:flex;flex-wrap:wrap;gap:6px 18px;font-size:14px;margin-top:4px}.keys i{display:inline-block;width:11px;height:11px;margin-right:7px;border-radius:2px;vertical-align:-1px}
.k-pin{background:color-mix(in srgb,var(--text) 65%,var(--panel))}.k-cyc{background:var(--red)}.k-blade{background:var(--accent)}.k-blind{background:color-mix(in srgb,var(--gold) 45%,var(--panel))}
.readout{min-height:11em}.o{display:none}.o5{display:block}.readout p{margin:0}.rk{display:flex;justify-content:space-between;gap:10px;flex-wrap:wrap;font:700 13px/1.5 var(--mono);color:var(--muted)}.rk span:first-child{color:var(--accent);font-size:17px}
.bench .oscan{margin-top:12px;padding-top:12px;border-top:1px solid var(--rule)}.bench:has(.scan[open]) .oscan{display:block}.bench:has(.r1[open]) .after1{display:none}
.ok{color:var(--green)}.warn{color:var(--gold)}.bad{color:var(--red)}.no{color:var(--text)}
.ask{font:700 12px/1.5 var(--mono);letter-spacing:.06em;color:var(--muted);margin:10px 0 6px}
.bench details{border:0;margin-top:6px}.bench summary{list-style:none;display:flex;justify-content:space-between;align-items:baseline;gap:10px;padding:8px 12px;border:1px solid var(--rule);border-radius:7px;font-weight:400;font-size:15px;color:var(--muted)}.bench summary::-webkit-details-marker{display:none}.bench summary b{font:700 14px var(--mono);color:var(--text)}.bench summary:hover{border-color:var(--accent)}
.bench:not(:has(.rev[open])) .r5 summary{border-color:var(--accent);background:var(--wash);color:var(--text)}
.bench .scan{margin-top:14px}.bench .scan[open] summary{border-color:var(--gold);color:var(--text)}
${states}
.note{color:var(--muted);font-size:15px;margin-top:18px}
.kp{display:grid;grid-template-columns:repeat(6,1fr);gap:30px 28px}.kp .step{grid-column:span 2;border-top:2px solid var(--accent);padding-top:14px}.kp .step:nth-child(n+4){grid-column:span 3}.kp h3{margin-bottom:8px}.kp p{font-size:16px}.so{color:var(--green)}
.odd td{background:color-mix(in srgb,var(--red) 10%,transparent)}
.two{display:grid;grid-template-columns:1fr 1fr;gap:36px}.loop,.plain{padding-left:22px;margin:14px 0}.loop li,.plain li{padding:5px 0}.loop li:last-child{color:var(--red);font-weight:700}.loop.good li:last-child{color:var(--green)}
@media(max-width:860px){.bench{grid-template-columns:minmax(0,1fr);padding:14px 14px 18px;gap:12px}.bench figure{position:sticky;top:0;z-index:1;background:var(--panel);margin:0 -14px;padding:0 14px;border-radius:14px}.machine{max-height:48vh}.two,.kp{grid-template-columns:minmax(0,1fr)}.kp .step,.kp .step:nth-child(n+4){grid-column:auto}.bench summary{padding:9px 11px}.controls{display:flex;flex-direction:column}.readout{min-height:9em;order:1;margin-top:14px}.bench .keys{order:2}}
@media(max-width:560px){th,td{font-size:13px;padding:9px 4px}th{text-transform:none}}
`;
const js=`<script>
(() => {
  const revs = [1,2,3,4,5].map(i => document.querySelector('.bench .r' + i));
  const lift = i => { revs.forEach((d,j) => { d.open = j === i; }); };
  const now = () => { const i = revs.findIndex(d => d.open); return i < 0 ? 4 : i; };
  document.querySelectorAll('.machine .pl').forEach((g,i) => g.addEventListener('click', () => lift(i)));
  const bench = document.querySelector('.bench');
  bench.addEventListener('keydown', e => {
    const step = {ArrowLeft:-1,ArrowRight:1,ArrowUp:-1,ArrowDown:1}[e.key];
    if (!step) return;
    e.preventDefault();
    const i = Math.min(4, Math.max(0, now() + step));
    lift(i); revs[i].querySelector('summary').focus();
  });
})();
</script>`;
const lic=readFileSync(join(ANATOMY,'LICENSE'),'utf8').trim();
const out=shell.replace('{{TITLE}}','Darkmatter').replace('{{SUBJECT_CSS}}',()=>figcss+css+pageCss+`.lic summary{font-weight:400;padding:4px 0}.lic pre{font-size:12px;white-space:pre-wrap}.lic{border:0;width:100%}`).replace('{{CATEGORY}}','Code observatories').replace('{{EXPLANATION_HTML}}',()=>html)
 .replace('{{CREDIT}}',()=>`<span>Independent review of <a href="https://github.com/DecapodLabs/darkmatter/tree/${SHA}">DecapodLabs/darkmatter</a>, MIT, at 23057ce. Drawing kit: <a href="https://github.com/wheresryan22/anatomy">Anatomy</a> by Ryan, MIT.</span><details class="lic"><summary>Anatomy license</summary><pre>${lic}</pre></details>`)
 .replace('</body>',()=>js+'\n</body>');
writeFileSync(R+'reviews/darkmatter.html',out);console.log(out.length,(out.match(/{{/g)||[]).length);
