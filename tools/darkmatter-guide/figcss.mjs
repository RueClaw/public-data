export const figcss=`
.machine{--pp:var(--panel);--ink:var(--text);--m0:light-dark(color-mix(in srgb,var(--text) 15%,var(--panel)),color-mix(in srgb,var(--text) 3%,var(--panel)));--m1:light-dark(color-mix(in srgb,var(--text) 11%,var(--panel)),color-mix(in srgb,var(--text) 5%,var(--panel)));--m2:light-dark(color-mix(in srgb,var(--text) 7%,var(--panel)),color-mix(in srgb,var(--text) 8%,var(--panel)));--m3:light-dark(color-mix(in srgb,var(--text) 4%,var(--panel)),color-mix(in srgb,var(--text) 11%,var(--panel)));--mt:light-dark(color-mix(in srgb,#fff 60%,var(--panel)),color-mix(in srgb,var(--text) 15%,var(--panel)));
--hi:color-mix(in srgb,var(--text) 88%,var(--panel));--mid:color-mix(in srgb,var(--text) 50%,var(--panel));--lo:color-mix(in srgb,var(--text) 32%,var(--panel));--faint:color-mix(in srgb,var(--text) 19%,var(--panel));--lit:var(--accent)}
.machine{display:block;width:100%;height:auto;overflow:visible}
.machine path,.machine circle{vector-effect:non-scaling-stroke}
.iso-fill{fill:var(--pp)}.s0{fill:var(--m0)}.s1{fill:var(--m1)}.s2{fill:var(--m2)}.s3{fill:var(--m3)}.iso-top{fill:var(--mt)}
.iso-halo{fill:light-dark(#0002,#0008);filter:blur(9px)}
.iso-line{fill:none;stroke:var(--lo);stroke-width:.75px;stroke-linecap:round;stroke-linejoin:round}
.iso-line.t-hi{stroke:var(--hi)}.iso-line.t-mid{stroke:var(--mid)}.iso-line.t-faint{stroke:var(--faint)}.iso-line.t-lit{stroke:var(--lit)}
.iso-dots circle{fill:var(--text);opacity:.5}.iso-dots.t-lo circle{opacity:.28}
.iso-face-text{font-family:var(--mono);font-size:5px;font-weight:700;text-anchor:middle;fill:var(--hi)}
.plate-name .iso-face-text{font-size:4px;fill:var(--mid)}
.plate-face{fill:var(--m1)}.recess{fill:var(--pp)}
.pin>.s0{fill:var(--mid)}.pin>.s3,.pin>.iso-top{fill:var(--hi)}
.cyc>.s0{fill:var(--red)}.cyc>.s3,.cyc>.iso-top{fill:color-mix(in srgb,var(--red) 60%,var(--text))}.cyc>.iso-edge{stroke:var(--red)}
.blade>.s0{fill:color-mix(in srgb,var(--accent) 34%,var(--pp))}.blade>.s3,.blade>.iso-top{fill:color-mix(in srgb,var(--accent) 62%,var(--pp))}
.needle .iso-line{stroke-width:2px}
.blind-cloth{fill:color-mix(in srgb,var(--gold) 20%,var(--pp))}
`;
