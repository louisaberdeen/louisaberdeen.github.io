```{=html}
<div class="cm-demo" id="cm-demo">
  <div class="cm-sentence" id="cm-sentence"></div>
  <table id="cm-mask"></table>
</div>

<style>
.cm-demo { border:1px solid var(--surface); border-radius:8px; padding:1rem; margin:1.5rem 0;
  display:flex; flex-direction:column; align-items:center; gap:.8rem; }
.cm-demo .cm-sentence span { display:inline-block; padding:.1rem .45rem; margin:0 .1rem; border-radius:4px;
  cursor:pointer; color:var(--ink); }
.cm-demo .cm-sentence span.on { background:var(--accent); color:var(--on-accent); }
.cm-demo .cm-sentence span.seen { background:color-mix(in srgb, var(--accent) 30%, transparent); }
.cm-demo .cm-sentence span.future { opacity:.35; }
.cm-demo table { border-collapse:separate; border-spacing:3px; margin:0; font-size:.85rem; }
.cm-demo th { font-weight:normal; color:var(--muted); padding:0 .3rem; border:0; text-align:center; }
.cm-demo td { width:2.4rem; height:1.8rem; padding:0; border:0; border-radius:3px; text-align:center;
  color:var(--ink); background:var(--surface); cursor:pointer; }
.cm-demo td.inf { color:var(--muted); background:color-mix(in srgb, var(--muted) 15%, transparent); }
.cm-demo tr.on td { background:color-mix(in srgb, var(--accent) 35%, transparent); }
.cm-demo tr.on td.inf { background:color-mix(in srgb, var(--accent2) 25%, transparent); color:var(--ink); }
.cm-demo tr.on th { color:var(--accent); }
</style>

<script>
(() => {
  const tokens = ["the", "cat", "sat", "on", "the", "mat"];
  const $ = id => document.getElementById(id);

  $("cm-sentence").innerHTML = tokens.map((t, i) => `<span data-i="${i}">${t}</span>`).join(" ");
  // row i = query token i; keys after it (j > i) are the future, so they get -inf
  $("cm-mask").innerHTML = `<tr><th></th>${tokens.map(t => `<th>${t}</th>`).join("")}</tr>` +
    tokens.map((t, i) => `<tr data-i="${i}"><th>${t}</th>` +
      tokens.map((_, j) => j > i ? `<td class="inf">−∞</td>` : `<td>0</td>`).join("") + `</tr>`).join("");

  function show(q) {
    document.querySelectorAll("#cm-sentence span").forEach((s, i) => {
      s.className = q === null ? "" : i === q ? "on" : i < q ? "seen" : "future";
    });
    document.querySelectorAll("#cm-mask tr[data-i]").forEach((r, i) => r.classList.toggle("on", i === q));
  }

  // hovering a word or a row highlights the same query in both
  $("cm-demo").addEventListener("mouseover", e => {
    const el = e.target.closest("[data-i]");
    show(el ? +el.dataset.i : null);
  });
  $("cm-demo").addEventListener("mouseleave", () => show(null));
})();
</script>
```
