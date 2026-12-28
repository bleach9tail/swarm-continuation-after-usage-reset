// The look of the game: our own WebGL2 shaders for soft contact shadows, glow, crisp edges and color,
// plus the surfaces (wood, brick, cloth, leaves, grass, paving, sand and sea).
// ---------- how strong is this graphics chip? A tenth of a second of plain sums, before anything is built ----------
const GPU = (() => {
  const o = { name: '', tf: 1, ms: 0 }; if (window.TF != null) { o.tf = +window.TF; return o; } try {
    const c = document.createElement('canvas'), g = c.getContext('webgl2', { powerPreference: 'high-performance', antialias: false }), t00 = performance.now(), e = g.getExtension('WEBGL_debug_renderer_info'); c.width = c.height = 1024; o.name = String(g.getParameter(e ? e.UNMASKED_RENDERER_WEBGL : g.RENDERER));
    const P = g.createProgram(), sh = (t, x) => { const s = g.createShader(t); g.shaderSource(s, '#version 300 es\nprecision highp float;' + x); g.compileShader(s); g.attachShader(P, s); }; sh(g.VERTEX_SHADER, 'void main(){gl_Position=vec4(gl_VertexID==1?3.:-1.,gl_VertexID==2?3.:-1.,0.,1.);}');
    sh(g.FRAGMENT_SHADER, 'out vec4 o;void main(){vec4 v=fract(gl_FragCoord.xyyx*vec4(.13,.27,.31,.43));for(int i=0;i<64;i++)v=fract(v*1.31+v.yzwx*.7+.1);o=v;}'); g.linkProgram(P); g.useProgram(P); const px = new Uint8Array(4), run = n => { const t = performance.now(); for (let i = 0; i < n; i++) g.drawArrays(g.TRIANGLES, 0, 3); g.readPixels(0, 0, 1, 1, g.RGBA, g.UNSIGNED_BYTE, px); return performance.now() - t; };
    g.viewport(0, 0, 128, 128); run(1); g.viewport(0, 0, 1024, 1024); let n = 1, best = 0; for (let k = 0; k < 40; k++) { const t = run(n); best = Math.max(best, n * .94 / t); if (performance.now() - t00 > 110) break; if (t < 6) n = Math.min(256, n * 2); } o.tf = +best.toFixed(3); o.ms = Math.round(performance.now() - t00); g.getExtension('WEBGL_lose_context')?.loseContext(); } catch { } return o;
})();
const LOOK = (() => { try { return localStorage.getItem('sfi_look') || 'auto'; } catch { return 'auto'; } })(), LITE = LOOK === 'fast' || LOOK !== 'best' && GPU.tf < 1.1; // small chips get simpler surfaces, which also load much faster
// Random numbers for every surface come from one little picture, which is far quicker than working them out for every dot on the screen
const NZ = (() => { const n = 512, d = new Uint8Array(n * n * 4); let a = 77617; for (let i = 0; i < d.length; i++) { a = a + 0x6d2b79f5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; d[i] = (t ^ t >>> 14) >>> 24; } const t = new THREE.DataTexture(d, n, n, THREE.RGBAFormat); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.magFilter = t.minFilter = THREE.LinearFilter; t.generateMipmaps = false; t.needsUpdate = true; return { value: t }; })();
THREE.ShaderMaterial.prototype.onBeforeCompile = function (s) { if (/uNz/.test(s.fragmentShader + s.vertexShader)) s.uniforms.uNz = NZ; };
const NOISE = `${LITE ? '\n#define LITE\n' : ''}uniform highp sampler2D uNz;float Hh(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
float Nn(vec2 p){vec2 i=floor(p),f=p-i;return textureLod(uNz,(i+f*f*(3.-2.*f)+.5)/512.,0.).x;}
vec2 H2(vec2 p){return vec2(Hh(p),Hh(p+17.7));}
vec3 Vv(vec2 p,float j){vec2 n=floor(p),f=p-n+(j-1.)*.5;ivec2 N=ivec2(n);float a=9.,b=9.,id=0.;for(int y=-1;y<2;y++)for(int x=-1;x<2;x++){vec4 h=texelFetch(uNz,(N+ivec2(x,y))&511,0);vec2 o=h.yz*j-f+vec2(x,y);float d=dot(o,o);if(d<a){b=a;a=d;id=h.w;}else if(d<b)b=d;}a=sqrt(a);return vec3(a,sqrt(b)-a,id);}
`;
const FX = (() => {
  const VS = 'varying vec2 u;void main(){u=uv;gl_Position=vec4(position.xy,0.,1.);}', V2 = (x = 0, y = 0) => ({ value: new THREE.Vector2(x, y) }), T = () => ({ value: null }), N = v => ({ value: v });
  const mat = (uniforms, fragmentShader, o) => new THREE.ShaderMaterial({ uniforms, vertexShader: VS, fragmentShader: 'varying vec2 u;' + fragmentShader, depthTest: false, depthWrite: false, toneMapped: false, ...o });
  let main, near, ao = [], bl = [], df = [], ry = [], M, qs, qc, quad, w0 = 0, h0 = 0; const S = { q: 3, exp: 1 };
  const rt = (w, h, o) => new THREE.WebGLRenderTarget(Math.max(2, w | 0), Math.max(2, h | 0), { type: THREE.HalfFloatType, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, depthBuffer: false, ...o });
  S.init = () => {
    qs = new THREE.Scene(); qc = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1); quad = new THREE.Mesh(new THREE.PlaneGeometry(2, 2)); quad.frustumCulled = false; qs.add(quad);
    M = {
      ao: mat({ D: T(), iP: N(new THREE.Matrix4()), R: N(new THREE.Vector4(0, 0, 1, 1)), px: V2(), rad: N(1), sc: N(1), asp: N(1) }, `uniform sampler2D D;uniform mat4 iP;uniform vec4 R;uniform vec2 px;uniform float rad,sc,asp;
        vec3 vp(vec2 q){vec4 h=iP*vec4((q-R.xy)/R.zw*2.-1.,texture2D(D,q).x*2.-1.,1.);return h.xyz/h.w;}
        void main(){if(texture2D(D,u).x>.99999){gl_FragColor=vec4(1.,900.,0.,1.);return;}vec3 p=vp(u),a=vp(u+vec2(px.x,0.))-p,b=p-vp(u-vec2(px.x,0.)),c=vp(u+vec2(0.,px.y))-p,d=p-vp(u-vec2(0.,px.y));
        vec3 n=normalize(cross(abs(a.z)<abs(b.z)?a:b,abs(c.z)<abs(d.z)?c:d));float z=-p.z,rr=rad*(1.+z*.012),r=min(rr*sc/z,.2),oc=0.,an=6.2831*fract(52.98*fract(dot(floor(gl_FragCoord.xy),vec2(.0671,.00584)))),r2=rr*rr;
        for(int i=0;i<12;i++){float t=(float(i)+.5)/12.,bg=mod(float(i),3.)<.5?2.3:1.;an+=2.4;vec3 v=vp(u+vec2(cos(an)/asp,sin(an))*t*r*bg)-p;float vv=dot(v,v),f=max(1.-vv/(r2*bg*bg),0.);oc+=f*f*f*max((dot(v,n)-.012-z*.0012)/(vv+.012),0.)*rr;}
        gl_FragColor=vec4(clamp(1.-oc/12.*1.25,0.,1.),z,0.,1.);}`),
      blur: mat({ A: T(), dir: V2() }, `uniform sampler2D A;uniform vec2 dir;void main(){vec2 c=texture2D(A,u).xy;float s=c.x,w=1.;for(int i=-3;i<4;i++){if(i==0)continue;vec2 q=texture2D(A,u+dir*float(i)).xy;float k=exp(-float(i*i)*.12)*max(0.,1.-abs(q.y-c.y)/(c.y*.035+.04));s+=q.x*k;w+=k;}gl_FragColor=vec4(s/w,c.y,0.,1.);}`),
      down: mat({ A: T(), px: V2(), th: N(0) }, `uniform sampler2D A;uniform vec2 px;uniform float th;vec3 g(vec2 o){vec3 c=min(texture2D(A,u+o*px).rgb,vec3(12.));if(th>0.){float m=max(c.r,max(c.g,c.b));c*=smoothstep(th,th+.7,m);}return c;}void main(){gl_FragColor=vec4(g(vec2(0.))*.5+(g(vec2(1.,1.))+g(vec2(-1.,1.))+g(vec2(1.,-1.))+g(vec2(-1.,-1.)))*.125,1.);}`),
      up: mat({ A: T(), px: V2() }, `uniform sampler2D A;uniform vec2 px;vec3 g(float x,float y){return texture2D(A,u+vec2(x,y)*px).rgb;}void main(){gl_FragColor=vec4((g(-2.,0.)+g(2.,0.)+g(0.,2.)+g(0.,-2.)+2.*(g(1.,1.)+g(-1.,1.)+g(1.,-1.)+g(-1.,-1.)))/12.,1.);}`, { blending: THREE.AdditiveBlending, transparent: true }),
      ray: mat({ C: T(), D: T(), s: V2() }, `uniform sampler2D C,D;uniform vec2 s;void main(){vec2 d=(s-u)*.032,q=u+d*fract(52.98*fract(dot(gl_FragCoord.xy,vec2(.0671,.00584))));vec3 a=vec3(0.);float w=1.;for(int i=0;i<20;i++){if(q.x>0.&&q.x<1.&&q.y>0.&&q.y<1.)a+=min(texture2D(C,q).rgb,vec3(2.5))*step(.99998,texture2D(D,q).x)*w;else if(q.y>=1.)a+=vec3(1.,.95,.85)*.55*w;w*=.955;q+=d;}gl_FragColor=vec4(a*.05,1.);}`),
      near: mat({ C: T(), k: V2() }, 'uniform sampler2D C;uniform vec2 k;void main(){float m=1.;for(int y=0;y<21;y++)for(int x=0;x<21;x++)m=min(m,textureLod(C,u+vec2(float(x)-10.,float(y)-10.)*k,0.).a);gl_FragColor=vec4(step(m,.99));}'), // where people are, in big squares, so the bold line is only looked for close to them
      out: mat({ Kn: T(), Y: T(), hY: N(0), yc: N(new THREE.Color()), C: T(), D: T(), A: T(), B: T(), px: V2(), nf: V2(.5, 1500), ex: N(1), hA: N(1), hB: N(1), hX: N(0), nk: N(0), oS: N(1), nt: U.night, ht: U.heat, tm: U.time, R: N(new THREE.Vector4(0, 0, 1, 1)) }, `uniform sampler2D C,D,A,B,Y,Kn;uniform float ht,tm;uniform vec3 yc;uniform vec2 px,nf;uniform float hY,ex,hA,hB,hX,nt,nk,oS;uniform vec4 R;
        float lu(vec2 o){return sqrt(min(dot(textureLod(C,u+o*px,0.).rgb,vec3(.3,.6,.1)),1.6));}
        vec3 soft(){float a=lu(vec2(-1.,-1.)),b=lu(vec2(1.,-1.)),c=lu(vec2(-1.,1.)),d=lu(vec2(1.,1.)),m=lu(vec2(0.)),lo=min(m,min(min(a,b),min(c,d))),hi=max(m,max(max(a,b),max(c,d)));vec3 k=textureLod(C,u,0.).rgb;if(hi-lo<max(.04,hi*.1))return k;vec2 e=vec2(c+d-a-b,a+c-b-d);e=clamp(e/(min(abs(e.x),abs(e.y))+max((a+b+c+d)*.03,.008)),-8.,8.)*px;vec3 A1=.5*(textureLod(C,u-e*.1667,0.).rgb+textureLod(C,u+e*.1667,0.).rgb),B1=A1*.5+.25*(textureLod(C,u-e*.5,0.).rgb+textureLod(C,u+e*.5,0.).rgb);float l=sqrt(min(dot(B1,vec3(.3,.6,.1)),1.6));return l<lo||l>hi?A1:B1;} // smooth edges for the lighter settings
        float iz(vec2 o){return 1./nf.x-texture2D(D,u+o*px).x*(nf.y-nf.x)/(nf.x*nf.y);}
        float line(float z0,float a0){if(textureLod(Kn,u,0.).r<.5)return 0.;float H=1./px.y,rm=clamp(H*.0066,1.8,11.),lo=max(1.1,H*.0016),o=0.;for(int i=0;i<16;i++){float an=float(i)*2.39996+.3,q=i<5?lo:i<10?max(rm*.5,lo):rm;vec2 w=vec2(cos(an),sin(an))*q*px;float m=1.-textureLod(C,u+w,0.).a;if(m<.04)continue;float zs=1./max(1./nf.x-textureLod(D,u+w,0.).x*(nf.y-nf.x)/(nf.x*nf.y),1e-5);if(a0<.03?zs>z0-.17-z0*.01:zs>z0+.03)continue;o=max(o,m*clamp(clamp(.046*oS*H/zs,lo+.35,rm)-q+.9,0.,1.));}return o;} // the bold line around everybody
        vec3 tone(vec3 c){float l=max(c.r,max(c.g,c.b))+1e-5;l*=.86;c*=.86;vec3 a=c*(2.51*c+.03)/(c*(2.43*c+.59)+.14);float m=l*(2.51*l+.03)/(l*(2.43*l+.59)+.14);return clamp(mix(a,c/l*m,.55),0.,1.);} // a film curve that keeps bright colours from going neon or grey
        void main(){vec3 c=texture2D(C,ht>.01?u+vec2(sin(u.y*170.+tm*4.)+sin(u.y*71.-tm*3.),0.)*.0011*ht*smoothstep(18.,70.,1./max(iz(vec2(0.)),1e-5)):u).rgb;if(hX>.5&&ht<=.01)c=soft();float a0=textureLod(C,u,0.).a;float a=hA>.5?texture2D(A,u).x:1.;
        float z=iz(vec2(0.)),fz=1./max(z,1e-5);
        {float ao=pow(a,1.8),lm=dot(c,vec3(.3,.6,.1));vec3 al=clamp(c/(lm*1.6+.12),0.,1.);c*=mix(mix(vec3(.12,.12,.2),al*.55,.5),vec3(1.),ao);} // light bounces a little of each colour into its own corners
        {float y=dot(c,vec3(.3,.6,.1)),k=nt*nk*(1.-smoothstep(.55,1.5,y));c=mix(c,mix(vec3(y),c,.72)*vec3(.5,.6,1.02),k*.66);}
        if(hY>.003)c+=texture2D(Y,u).rgb*yc*hY;
        if(hB>.5)c+=texture2D(B,u).rgb*(.06+.15*nt)*(.12+.88*a0);
        c=mix(c,vec3(.022,.012,.034),line(fz,a0));
        c=tone(c*ex);float y=dot(c,vec3(.2126,.7152,.0722));{float mx=max(c.r,max(c.g,c.b)),s=(mx-min(c.r,min(c.g,c.b)))/(mx+1e-4);c=max(mix(vec3(y),c,mix(1.5,1.04,smoothstep(.25,.9,s))),0.);}{float k=max(y-.46,0.);c*=1.-k*k*.7/max(y,.01);} /* bright whites roll off softly, so snow and white walls do not glare on a big TV */ c=mix(c,c*vec3(1.035,1.,.955),y)+vec3(.0,.003,.012)*(1.-y)*(1.-y);
        vec2 q=(u-R.xy)/R.zw-.5;c*=1.-dot(q,q)*.22;c=mix(c*12.92,1.055*pow(max(c,vec3(.0031)),vec3(1./2.4))-.055,step(.0031308,c));c=mix(c,c*c*(3.-2.*c),.62*(1.-smoothstep(.55,.98,dot(c,vec3(.3,.6,.1)))));c+=(fract(52.98*fract(dot(gl_FragCoord.xy,vec2(.0671,.00584))))-.5)/255.;gl_FragColor=vec4(c,1.);}`)
    };
    S.half = !!GL.extensions.get('EXT_color_buffer_float') || !!GL.extensions.get('EXT_color_buffer_half_float');
  };
  S.size = (w, h) => {
    if (w === w0 && h === h0) return; w0 = w; h0 = h; [main, near, ...ao, ...bl, ...ry].forEach(r => r?.dispose()); main?.depthTexture?.dispose(); const d = new THREE.DepthTexture(w, h, THREE.UnsignedIntType);
    main = rt(w, h, { type: S.half ? THREE.HalfFloatType : THREE.UnsignedByteType, depthBuffer: true, samples: S.aa ?? (S.q > 1 ? 4 : 0), depthTexture: d }); ao = S.half ? [rt(w / 2, h / 2), rt(w / 2, h / 2)] : []; bl = S.half ? [2, 4, 8, 16, 32].map(k => rt(w / k, h / k)) : []; ry = S.half ? [rt(w / 4, h / 4)] : []; near = rt(w / 16, h / 16, { type: THREE.UnsignedByteType, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter });
  };
  const pass = (m, to, clear = true) => { quad.material = m; GL.setRenderTarget(to); GL.autoClear = clear; GL.render(qs, qc); GL.autoClear = true; };
  S.reset = () => { w0 = 0; }; S.compile = c => { for (const k in M) { quad.material = M[k]; GL.compile(qs, qc); } };
  S.render = (scene, cam, r, o = {}) => { // r: the part of the canvas to fill, in css pixels from the bottom left
    const pr = GL.getPixelRatio(), W1 = Math.floor(innerWidth * pr), H1 = Math.floor(innerHeight * pr); S.size(W1, H1); const v = r ? [r[0] * pr, r[1] * pr, r[2] * pr, r[3] * pr] : [0, 0, W1, H1], R = [v[0] / W1, v[1] / H1, v[2] / W1, v[3] / H1];
    main.viewport.set(...v); main.scissor.set(...v); main.scissorTest = !!r; GL.setRenderTarget(main); GL.render(scene, cam); S.info = [GL.info.render.calls, GL.info.render.triangles];
    const asp = W1 / H1, sc = cam.projectionMatrix.elements[5] * .5 * R[3], A = S.q > 1 && ao.length && !o.flat, B = S.q > 0 && bl.length;
    if (A) { const m = M.ao.uniforms; m.D.value = main.depthTexture; m.iP.value.copy(cam.projectionMatrixInverse); m.R.value.set(...R); m.px.value.set(1 / W1, 1 / H1); m.rad.value = o.rad || 1.1; m.sc.value = sc; m.asp.value = asp; pass(M.ao, ao[0]); const b = M.blur.uniforms; b.A.value = ao[0].texture; b.dir.value.set(2 / W1, 0); pass(M.blur, ao[1]); b.A.value = ao[1].texture; b.dir.value.set(0, 2 / H1); pass(M.blur, ao[0]); }
    if (B) { const d = M.down.uniforms; bl.forEach((t, i) => { const s = i ? bl[i - 1] : main; d.A.value = s.texture; d.px.value.set(1 / s.width, 1 / s.height); d.th.value = i ? 0 : 1.12; pass(M.down, t); }); for (let i = bl.length - 1; i; i--) { M.up.uniforms.A.value = bl[i].texture; M.up.uniforms.px.value.set(1 / bl[i].width, 1 / bl[i].height); pass(M.up, bl[i - 1], false); } }
    const RY = o.ray > .01 && S.q > 1 && ry.length && !r;
    if (RY) { const m = M.ray.uniforms; m.C.value = main.texture; m.D.value = main.depthTexture; m.s.value.set(...o.sun); pass(M.ray, ry[0]); }
    const f = M.out.uniforms; f.hY.value = RY ? o.ray : 0; f.Y.value = RY ? ry[0].texture : null; if (o.yc) f.yc.value.copy(o.yc); f.C.value = main.texture; f.D.value = main.depthTexture; f.A.value = A ? ao[0].texture : null; f.B.value = B ? bl[0].texture : null; f.hA.value = +A; f.hB.value = +B; f.hX.value = +(!(S.aa ?? 4) || S.aa === 2); f.px.value.set(1 / W1, 1 / H1); f.nf.value.set(cam.near, cam.far); f.ex.value = S.exp * (o.exp || 1); f.nk.value = o.nk || 0; f.oS.value = sc; f.R.value.set(...R);
    { const m = M.near.uniforms; m.C.value = main.texture; m.k.value.set((.5 / near.width + 12 / W1) / 10, (.5 / near.height + 12 / H1) / 10); pass(M.near, near); M.out.uniforms.Kn.value = near.texture; }
    GL.setRenderTarget(null); if (r) { GL.setScissorTest(true); GL.setScissor(...r); } pass(M.out, null); GL.setScissorTest(false);
  };
  return S;
})();

// ---------- real surfaces, scanned from photos (Poly Haven, CC0): relief and shading in one texture, colored by the game ----------
const SCANS = 10, scanTex = (d, s) => { const t = new THREE.DataArrayTexture(d, s, s, SCANS); t.format = THREE.RGBAFormat; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearMipmapLinearFilter; t.generateMipmaps = true; t.anisotropy = 2; t.needsUpdate = true; return t; };
const SCAN = { value: scanTex(new Uint8Array(SCANS * 4).fill(128), 1) };
{ const im = new Image(); im.onload = () => { const N = 512, c = document.createElement('canvas'), x = c.getContext('2d', { willReadFrequently: true }), out = new Uint8Array(N * N * 4 * SCANS); c.width = N * 3; c.height = N;
  for (let l = 0; l < SCANS; l++) { x.drawImage(im, 0, l * N, N * 3, N, 0, 0, N * 3, N); const d = x.getImageData(0, 0, N * 3, N).data; for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) { const o = ((l * N + N - 1 - j) * N + i) * 4, q = (j * N * 3 + i) * 4; out[o] = d[q]; out[o + 1] = d[q + N * 4]; out[o + 2] = d[q + N * 8]; out[o + 3] = 255; } }
  const old = SCAN.value; SCAN.value = scanTex(out, N); old.dispose(); }; im.src = 'scans.webp'; }
// scan(): look one up. uv in tiles, X and Y are how uv changes per pixel; adds relief to gG and returns light and dark around 1
const SCANGL = `uniform mediump sampler2DArray uSc;vec2 gG=vec2(0.);
float scan(float l,vec2 uv,vec2 X,vec2 Y,float relief,float k){vec3 s=textureGrad(uSc,vec3(uv,l),X,Y).rgb;vec2 n=s.xy*2.-1.;gG-=vec2(dot(n,X),dot(n,Y))*relief;return mix(1.,s.z*2.,k);}
vec3 bumpN(vec3 P,vec3 N,float h,float fdr){vec3 x=dFdx(P),y=dFdy(P),a=cross(y,N),b=cross(N,x);float d=dot(x,a)*fdr;vec3 g=sign(d)*((dFdx(h)+gG.x)*a+(dFdy(h)+gG.y)*b);g*=min(1.,abs(d)*1.1/max(length(g),1e-9));return normalize(abs(d)*N-g);}
`;

// ---------- surfaces. Every part of a model carries what it is made of and where you are on it ----------
const DETAIL = NOISE + SCANGL + `varying vec4 vQ;varying vec2 vU;varying vec3 vWp;uniform vec3 uIs;float gH,gRo,gMe;vec3 gEm;
void surf(inout vec3 c,float fd){gH=0.;gMe=0.;gRo=-1.;gEm=vec3(0.);int t=int(floor(vQ.w+.002));float sd=fract(vQ.w+.002)*97.;vec3 p=vQ.xyz,g=abs(normalize(cross(dFdx(p),dFdy(p))+1e-9));vec3 Px=dFdx(p),Py=dFdy(p);vec2 q,qx,qy;if(g.x>g.y&&g.x>g.z){q=p.zy;qx=Px.zy;qy=Py.zy;}else if(g.y>g.z){q=p.xz;qx=Px.xz;qy=Py.xz;}else{q=p.xy;qx=Px.xy;qy=Py.xy;}
float sl=-1.,rl=0.,sk=1.;vec2 su=vec2(1.);bool tn=false;
if(t>=20&&t<29){float a=Nn(p.xy*3.1+p.z*2.3+sd),b=Nn(q*26.+sd);if(t==24){vec2 k=q*vec2(9.,11.);float rw=floor(k.y);k.x+=mod(rw,2.)*.5;vec2 f=fract(k)-vec2(.5,1.);float r1=length(f*vec2(1.,.9)),id=Hh(floor(k)+sd),e=smoothstep(.98,.5,r1);c*=mix(1.,.72+.36*e,.35+.65*fd)*(.93+.14*id);c+=c*c*.22*smoothstep(.75,.2,r1);gH=e*.006;gRo=.34;}else if(t==28){c*=.95+.1*a;gRo=.24;}else{c*=.9+.16*a+.05*b*fd;gRo=.85;
if(t==21){float s=sin(p.z*15.+p.y*4.+abs(p.x)*12.+(a-.5)*4.),k=smoothstep(.3,.65,s)*smoothstep(-.08,.1,p.y);c=mix(c,c*.48,k*.85);}
if(t==22){vec3 v=Vv(q*5.+sd,.9);c=mix(c,c*.5,smoothstep(.3,.22,v.x)*step(.35,v.z));}if(t==23)c=mix(c,vec3(.95,.92,.86),smoothstep(.5,.56,Nn(p.xy*2.4+p.z*3.+sd)));}}
else if(t==0){c*=.97+.05*Nn(q*1.7+sd);sl=0.;su=vec2(.42);rl=.55;sk=.34;gRo=.5;}
else if(t==1){if(g.x>.8){q=p.yz;qx=Px.yz;qy=Py.yz;}c*=.84+.26*fract(sd*.37)+.12*Nn(q*vec2(1.1,3.)+sd);sl=1.;su=vec2(.62,.45);tn=true;rl=1.;sk=1.;gRo=.46;}
else if(t==2){c*=.95+.08*Nn(q*1.3+sd);sl=1.;su=vec2(.5,.36);tn=true;rl=1.1;sk=.8;if(g.y<.6){float r=fract(q.y/.4),l=smoothstep(0.,.09,r);c*=mix(.7,1.,l)*(.96+.07*r);gH=(1.-r)*.03*l;}gRo=.6;}
else if(t==3){float b=Nn(vec2(q.x*4.5+Nn(q*2.3+sd)*2.4,q.y*1.9+sd)),b2=Nn(vec2(q.x*9.+Nn(q*4.)*2.,q.y*5.+sd));c*=.97+.04*b;gH+=b*.005;sl=3.;su=vec2(2.1);rl=.8;sk=.8;gRo=.88;}
else if(t==4){vec3 v=Vv(q*5.5+sd,.9);float l=smoothstep(.75,.1,v.x);c*=mix(1.,.62+.55*l+.2*v.z,.35+.65*fd);c+=c*vec3(.16,.2,-.1)*v.z*l;gH=l*.035*smoothstep(.075,.02,abs(qx.x)+abs(qy.x)+abs(qx.y)+abs(qy.y));gRo=.7;}
else if(t==5){float s=fract(q.x/.62+floor(sd)*.5);c*=(.86+.14*Nn(q*vec2(1.6,3.)+sd))*mix(.78,1.,smoothstep(0.,.05,min(s,1.-s)));sl=1.;su=vec2(.7,.5);tn=true;rl=1.3;sk=1.;gRo=.58;}
else if(t==6){c*=.86+.2*Nn(q*2.6+sd);sl=4.;su=vec2(.34);rl=1.3;sk=.95;gRo=.78;}
else if(t==7){float an=atan(p.y,p.z+1e-4),ar=1./max(dot(p.yz,p.yz),1e-5);qx=vec2((p.z*Px.y-p.y*Px.z)*ar,Px.x);qy=vec2((p.z*Py.y-p.y*Py.z)*ar,Py.x);q=vec2(an,p.x);c*=.86+.2*Nn(vec2(an*2.,p.x*1.4)+sd);sl=5.;su=vec2(.3183,.34);rl=1.1;sk=1.;gRo=.82;}
else if(t==8){if(g.y<.6){sl=2.;su=vec2(.29);rl=1.1;sk=1.;c*=.95+.1*Nn(q*.7);}else c*=.96;gRo=.8;}
else if(t==13){if(g.y>.6){vec3 a=Vv(p.xz*1.7,.95),b=Vv(p.xz*3.1+4.,.95);float n=Nn(p.xz*.12)*.7+Nn(p.xz*.5)*.4;c*=mix(vec3(.62,.72,.6),vec3(1.04,1.,.8),n);c*=.78+.3*smoothstep(.5,.15,a.x)*(.6+.6*a.z)+.16*smoothstep(.5,.2,b.x)*b.z;}else{c*=.85+.2*Nn(q*vec2(3.,.8));}gRo=.9;}
else if(t==31){float n=Nn(q*30.+sd),m=Nn(q*64.),k=smoothstep(.2,.8,n*.65+m*.35);c*=.74+.4*k;gH=k*.02*fd;gRo=.95;}
else if(t==14){vec3 v=Vv(q*15.+sd,.9),v2=Vv(q*8.+sd*1.7,.9);float k=smoothstep(.62,.08,v.x),k2=smoothstep(.7,.1,v2.x);c*=.42+.62*k*(.8+.4*sin(v.x*24.)*fd)+.34*k2;c+=vec3(.05,.035,.03)*k*k2;gH=(k*.02+k2*.018);gRo=.46;}
else if(t>14&&t<18||t==19){vec3 d=normalize(p);float a=acos(clamp(d.z,-1.,1.)),ri=t==19?1.12:t==17?.98:t==16?.74:.66,an=atan(d.y,d.x),k=smoothstep(ri,ri-.035,a),h=d.y/ri;vec3 w=vec3(.92,.9,.91)*mix(.66,1.,smoothstep(.62,.0,d.y));w=mix(w,vec3(.86,.6,.58),smoothstep(.9,1.35,a)*.5);if(t==19)w=c*.08;
float fb=Nn(vec2(an*13.,a*7.+sd))*.6+Nn(vec2(an*31.,a*3.))*.4;vec3 i=c*(.55+.75*fb)*mix(1.55,.62,smoothstep(-.75,.75,h));i+=(c*c*1.6+c*.35)*smoothstep(.25,.8,a/ri)*smoothstep(.2,-.8,h);i=mix(i,c*.12,smoothstep(.8,1.,a/ri));float pu=ri*(t==19?.52:.42);i=mix(i,c*.3,smoothstep(pu+.1,pu,a));i=mix(i,vec3(.012,.006,.014),smoothstep(pu,pu-.045,a));if(t==17)i=mix(c*.1,c*.5,smoothstep(.1,-.8,h));c=mix(w,i,k);
float hl=smoothstep(.2,.165,length((d.xy-vec2(-.21,.27))*vec2(1.,.9)))+.7*smoothstep(.085,.06,length(d.xy-vec2(.24,-.2)));if(t==16||t==19)hl+=.5*smoothstep(.05,.03,length(d.xy-vec2(.1,-.34)));gEm=vec3(.95,.97,1.)*min(hl,1.)*.95*step(0.,d.z);gRo=.06;}
else if(t==18){float s1=Nn(vec2(p.y*34.+sd,p.x*1.5)),s2=Nn(vec2(p.y*92.,p.x*2.6+sd)),s3=Nn(vec2(p.y*9.+sd,p.x*.8));c*=(.56+.42*s1+.3*s2*fd+.22*s3)*mix(.72,1.1,smoothstep(0.,.55,p.x));gH=(s1*.7+s2*.3)*.011;gRo=.52;}
else if(t==11){gRo=.2;}
else if(t==32){float k=Hh(floor(q*420.));c*=.97+.06*Nn(q*2.+sd)+.1*(k-.5)*fd;gRo=.1;gMe=.2;}
else if(t==33){c*=.95+.08*Nn(q*vec2(3.,40.)+sd);gRo=.2;gMe=.92;}
else if(t==34){gRo=.05;gMe=.25;}
else if(t==35){float n=Nn(q*2.6+sd),m=Nn(q*7.+sd+n*3.),o=Nn(q*19.+sd+m*4.);c*=.72+.3*n+.2*m;c*=mix(1.,.78+.42*o,fd);c=mix(c,c*vec3(1.25,1.14,.96),smoothstep(.66,.86,o)*.5*fd);gH=m*.03+o*.03;gRo=.95;}
else if(t==36||t==37){float b=Nn(q*vec2(26.,64.)+sd);if(t==37)c=mix(c,vec3(.86,.83,.77),smoothstep(.5,.535,Nn(p.xy*1.7+p.zz*vec2(1.9,2.3)+floor(sd))));c*=.88+.14*b*fd+.08*Nn(q*3.);gH=b*.0012;gRo=.6;}
else if(t==29){gRo=.62;}
else if(t==30){gRo=.82;}
#ifdef FOLK
if(t==3||t==30){vec2 k=p.xy*vec2(96.,80.);float kd=smoothstep(.85,.3,fwidth(k.x)+fwidth(k.y));if(kd>0.){float x=fract(k.x)-.5,y=fract(k.y+abs(x)*1.2),e=smoothstep(0.,.35,y)*smoothstep(1.,.6,y)*smoothstep(.5,.25,abs(x));c*=1.+(.13*e-.07)*kd;gH+=e*.0005*kd;}}
#endif
if(sl>=0.&&fd>.12){vec2 u=q*su,X=qx*su,Y=qy*su;if(tn){u=u.yx;X=X.yx;Y=Y.yx;}u+=sl==2.?vec2(0.):fract(vec2(sd*.37,sd*.61));float fs=min(1.,fd*1.2-.144);float L=scan(sl,u,X,Y,rl*fs/su.x,sk*fs);c*=L;gRo=clamp(gRo+(1.-L)*.18,.08,1.);}
// years of sun and rain: splashed soil at the foot of a wall, thin runs under ledges, tops a little faded
#ifndef LITE
if(uIs.z>.5&&t<9&&t!=4&&t!=3&&vWp.y<14.){float y=vWp.y-1.5,h=vWp.x+vWp.z,vf=1.-smoothstep(.35,.7,abs(vU.x)),n=Nn(vec2(h*1.3,vWp.y*1.1)+3.),b=smoothstep(.85,0.,y+(n-.5)*.7)*vf,r=smoothstep(.56,.82,Nn(vec2(h*5.3,vWp.y*.42+h*.2))*.75+Nn(vec2(h*13.,vWp.y*.8))*.25)*vf,m=Nn(vWp.xz*.6+vWp.y*.5);float ly=dot(c,vec3(.3,.6,.1));c=mix(c,mix(vec3(ly),vec3(.3,.25,.17),.45)*(.5+.5*ly),b*.42*step(-.1,y));c*=1.-.17*r;c*=.93+.13*m;gRo=min(1.,gRo+.12*b);}
#endif
gH*=fd;}
`;
// leaves turn in fall, blossoms come in spring, and snow settles on whatever faces up
const SEASF = `uniform float uSn;uniform vec3 uSe;
void seas(inout vec3 c){int t=int(floor(vQ.w+.002));float sd=fract(vQ.w+.002)*97.;bool lf=(t==4||t==12)&&c.g>c.b*1.15&&c.g>c.r*1.02;if(lf)c=mix(c,vec3(c.g*.4,c.g*.8,c.g*.22),.75*smoothstep(.9,1.7,c.b/max(c.r,.002)));float y=dot(c,vec3(.3,.6,.1));
#ifdef USE_INSTANCING
float S=uSe.z;
#else
float S=t==13?uSe.z:uSn;
#endif
if(lf||t==13){float h=fract(vU.y*7.+(lf?floor(sd*3.)*.21:0.));vec3 k=h<.34?vec3(2.5,.62,.1):h<.7?vec3(2.7,1.05,.12):vec3(2.6,1.65,.2);if(t==13)k=vec3(1.9,1.25,.35);c=mix(c,min(y*k*1.25,vec3(1.)),uSe.x*(t==13?.6:.92));c*=1.+uSe.y*.08;
if(lf&&t==4){float b=smoothstep(.52,.62,Nn(vQ.xy*3.+vQ.z*2.+sd));c=mix(c,vec3(1.,.55,.72)*(.7+.5*y),b*uSe.y*.8);}}
if(S>.01&&t!=3&&t!=7&&t!=9&&t!=11&&t<32){float n=Nn(vQ.xz*2.3+sd)*.6+Nn(vQ.xy*5.)*.4,k=smoothstep(.62-.3*n,.8-.2*n,t==12?abs(vU.x):vU.x)*smoothstep(0.,.5,S);if(t==12)k*=.8;if(lf)c=mix(c,c*.8+vec3(.1,.13,.14),S*.4);vec3 w=vec3(.71,.785,.885)*(.93+.1*n);c=mix(c,w,k);gH=mix(gH,n*.02,k);gRo=mix(gRo<0.?.6:gRo,.85,k);}}
`;
// whatever stands between you and the camera melts away softly, so you can always see yourself
const FADE = 'uniform vec4 uFd;\n', FADEM = `#include <clipping_planes_fragment>
if(uFd.w>0.){vec3 fq=-vViewPosition;float ft=dot(fq,uFd.xyz)/dot(uFd.xyz,uFd.xyz),fk=smoothstep(3.2,2.3,length(fq))*1.02;
#ifdef USE_INSTANCING
fk=max(fk,1.02*smoothstep(.8,.72,length(fq)/length(uFd.xyz)));if(ft<.95)fk=max(fk,1.02*smoothstep(1.,.85,length((fq-uFd.xyz*ft)*vec3(.62,1.,1.))/(uFd.w*3.4*ft+.6))*smoothstep(.97,.9,ft));
#endif
if(ft>.0&&ft<.93)fk=max(fk,smoothstep(1.,.78,length(fq-uFd.xyz*ft)/(uFd.w*(.3+.7*ft)))*smoothstep(.93,.87,ft)*1.02);fk=smoothstep(.4,.6,fk);if(fk>.01){if(fk>fract(52.98*fract(dot(floor(gl_FragCoord.xy),vec2(.0671,.00584)))))discard;}}`;
const fadeMat = m => { m.customProgramCacheKey = () => 'fade'; m.onBeforeCompile = s => { s.uniforms.uFd = U.fd; s.fragmentShader = FADE + s.fragmentShader.replace('#include <clipping_planes_fragment>', FADEM); }; return m; };
// skin glows a little where light fades into shadow; hair catches light along its strands
const SKINL = `outgoingLight+=gEm*(1.-uN*.35);
#if NUM_DIR_LIGHTS>0
{int pt=int(floor(vQ.w+.002));vec3 V=normalize(vViewPosition),Ld=directionalLights[0].direction,Lc=directionalLights[0].color;float lit=clamp(dot(reflectedLight.directDiffuse,vec3(1.))*3.,.12,1.);
if(pt==9||pt==10){float nl=dot(normal,Ld);outgoingLight+=diffuseColor.rgb*Lc*.2*clamp(nl*.5+.6,0.,1.)*(1.-lit);outgoingLight+=diffuseColor.rgb*Lc*vec3(.15,.035,.02)*exp(-nl*nl*7.)*mix(.35,1.,lit);outgoingLight+=diffuseColor.rgb*vec3(.09,.02,.015)*(1.-abs(rm*2.-1.));}
#ifdef USE_UV
if(pt==29){outgoingLight+=diffuseColor.rgb*Lc*.2*(1.-lit);vec3 T=normalize(vD.xyz+1e-5);vec3 H=normalize(Ld+V);float sh=(dot(diffuseColor.rgb,vec3(.33))-.2)*.5,th=dot(normalize(T+normal*(sh+.06)),H),t2=dot(normalize(T+normal*(sh-.1)),H),wr=clamp(dot(normal,Ld)*.6+.4,0.,1.)*lit;outgoingLight+=Lc*wr*(vec3(.075)*pow(sqrt(max(0.,1.-th*th)),90.)+(diffuseColor.rgb*.34+.008)*pow(sqrt(max(0.,1.-t2*t2)),20.));}
#endif
if(pt==18){vec3 T=normalize(viewMatrix[1].xyz-normal*dot(viewMatrix[1].xyz,normal)+1e-4);T=normalize(T+normal*(Nn(vec2(vQ.y*34.,vQ.x*2.))-.5)*.3);vec3 H=normalize(Ld+V);float th=dot(T,H),sn=sqrt(max(0.,1.-th*th)),wr=clamp(dot(normal,Ld)*.6+.4,0.,1.)*lit;outgoingLight+=Lc*wr*(vec3(.085)*pow(sn,120.)+(diffuseColor.rgb*.55+.012)*pow(sn,22.));}}
#endif
`;
// people are drawn like a cartoon: one clean step from light to shade, a small shine on the hair and a fine colored line around the edge
const TOONL = `
#if NUM_DIR_LIGHTS>0
{const vec3 W=vec3(.3,.6,.1);int kt=int(floor(vQ.w+.002));vec3 al=diffuseColor.rgb,Lc=directionalLights[0].color*.318,N=geometryNormal,V=normalize(vViewPosition);float L0=max(dot(Lc,W),.02),dd=dot(reflectedLight.directDiffuse,W)/max(dot(al,W),.004)/L0,fc=float(kt==9||kt==10),k=smoothstep(mix(.2,.0,fc),mix(.34,.3,fc),dd),nv=dot(N,V),hr=float(kt==29);
vec3 sh=mix(vec3(.42,.36,.5),vec3(.66,.48,.48),fc);vec3 tn=al*Lc*mix(sh,vec3(.9),k)+al*max(0.,dd-1.)*Lc*.6+reflectedLight.indirectDiffuse+gEm*(1.-uN*.35);
vec3 H=normalize(directionalLights[0].direction+V);float nh=dot(N,H);tn+=(al*.75+.03)*L0*hr*smoothstep(.955,.965,nh)*k;
tn+=totalEmissiveRadiance;float ln=smoothstep(1.9,.7,abs(nv)/max(fwidth(nv),1e-4))*smoothstep(30.,9.,length(vViewPosition));outgoingLight=mix(mix(outgoingLight,tn,.88),al*al*.35*L0+al*.07*L0,ln*.75);}
#endif
`;
// patterns on cloth. q is where on the cloth, A and B its two colors
const PRNGL = `float aa(float d,float w){return clamp(.5-d/max(w,1e-5),0.,1.);}
float hrt(vec2 p){p.x=abs(p.x);p.y=-p.y+.18;p*=1.05;if(p.y+p.x<0.)p=p;vec2 q=vec2(p.x,-p.y+.45);if(q.y+q.x>1.)return length(q-vec2(.25,.75))-.3535;return sqrt(min(dot(q-vec2(0.,1.),q-vec2(0.,1.)),dot(q-.5*max(q.x+q.y,0.),q-.5*max(q.x+q.y,0.))))*sign(q.x-q.y);}
float str(vec2 p,float n){float a=atan(p.x,p.y),s=6.2832/n;a=abs(mod(a+s*.5,s)-s*.5);p=length(p)*vec2(sin(a),cos(a));vec2 e=vec2(0.,1.),k=vec2(sin(s*.5),cos(s*.5))*.45;vec2 d=k-e;return (d.x*(p.y-e.y)-d.y*(p.x-e.x))/length(d)*-1.;}
vec3 rbw(float i){i=mod(i,6.);return i<1.?vec3(1.,.1,.1):i<2.?vec3(1.,.35,.05):i<3.?vec3(1.,.69,.07):i<4.?vec3(.11,.63,.2):i<5.?vec3(.08,.45,.87):vec3(.32,.17,.83);}
vec3 printC(int k,vec2 q,vec3 A,vec3 B){float w=fwidth(q.x)+fwidth(q.y);if(fwidth(q.x)>.4)w=fwidth(q.y)*2.;
if(k==1)return mix(A,B,aa(abs(fract(q.y*13.)-.5)-.22,w*13.));
if(k==2)return mix(A,B,aa(abs(fract(q.x*42.)-.5)-.09,w*42.));
if(k==3||k>=15&&k<=21||k==30||k==31){float s=k==3?20.:k==21?26.:k==18?13.:12.;vec2 u=q*s;float r=floor(u.y);u.x+=mod(r,2.)*.5;vec2 id=vec2(floor(u.x),r),f=fract(u)-.5;float h=Hh(id*1.7+3.1),an=(h-.5)*1.2,c=cos(an),n=sin(an),W=w*s*2.6;if(k!=3)f=mat2(c,-n,n,c)*f*2.6;else f*=2.6;
if(k==3)return mix(A,B,aa(length(f)-.72,W));if(k==15)return mix(A,B,aa(hrt(f*.95+vec2(0.,.0)),W));if(k==16)return mix(A,B,aa(str(f,5.),W));
if(k==17){float a=atan(f.x,f.y),l=length(f);A=mix(A,B,aa(l-(.55+.35*abs(cos(a*4.))),W));return mix(A,vec3(1.,.56,.03),aa(l-.26,W));}
if(k==18){vec2 g=vec2(abs(f.x)-.42,f.y+.35);A=mix(A,vec3(.05,.35,.08),aa(abs(length(f-vec2(0.,-.3))-.0)*0.+abs(abs(f.x)-.42*(1.-smoothstep(-.35,.8,f.y)))-.07,W)*step(-.35,f.y)*step(f.y,.8));return mix(A,vec3(.78,.02,.05),aa(length(g)-.34,W));}
if(k==19)return mix(A,B,aa(length(f*vec2(1.5,1.))-.22,W));if(k==20){float d=max(max(abs(f.x*1.2+f.y*.35-.0+(f.y>0.?.25:-.25))-.26,abs(f.y)-.95),-1.);return mix(A,B,aa(d,W));}
if(k==21){float d=abs(f.x)*abs(f.y)*9.+length(f)*.8-.7;return mix(A,mix(B,vec3(1.),.6),aa(d,W)*step(.35,h));}
if(k==30){float l=length(f);A=mix(A,B,aa(l-.85,W));A=mix(A,vec3(.05),aa(length(vec2(abs(f.x)-.3,f.y-.22))-.11,W));return mix(A,vec3(.05),aa(abs(length(f-vec2(0.,.05))-.5)-.07,W)*step(f.y,-.1));}
vec2 g=vec2(abs(f.x),f.y);float d=min(length((g-vec2(.45,.3))*vec2(.9,1.))-.45,length((g-vec2(.34,-.35))*vec2(1.1,1.))-.33);A=mix(A,B,aa(d,W));return mix(A,vec3(.03),aa(max(g.x-.06,abs(f.y)-.55),W));}
if(k==4){float a=aa(abs(fract(q.x*9.)-.5)-.25,w*9.),b=aa(abs(fract(q.y*9.)-.5)-.25,w*9.);return mix(A,B,(a+b)*.5);}
if(k==35){float a=aa(abs(fract(q.x*11.)-.5)-.25,w*11.),b=aa(abs(fract(q.y*11.)-.5)-.25,w*11.);return mix(A,B,abs(a-b));}
if(k==5){vec2 u=q*6.4;float a=aa(abs(fract(u.x)-.5)-.2,w*6.4),b=aa(abs(fract(u.y)-.5)-.2,w*6.4),t=.75+.25*sin((q.x+q.y)*700.)*step(w*700.,3.);A=mix(A,B,a*.5*t);A=mix(A,B,b*.5*t);float l=max(aa(abs(fract(u.x+.42)-.5)-.035,w*6.4),aa(abs(fract(u.y+.42)-.5)-.035,w*6.4));return mix(A,vec3(.95,.9,.8),l*.6);}
if(k==6)return mix(A,B,aa(abs(fract(q.y*9.+abs(fract(q.x*8.)-.5)*.9)-.5)-.24,w*12.));if(k==7)return mix(A,B,aa(abs(fract(q.y*9.+sin(q.x*40.)*.16)-.5)-.24,w*12.));
if(k==8){vec3 v=Vv(q*17.,.8);float n=Nn(q*50.);float r=smoothstep(.5,.42,v.x+n*.15)*step(.18,v.z),i=smoothstep(.27,.2,v.x+n*.1);return mix(mix(A,A*.14,r),A*.55,i*step(.18,v.z));}
if(k==9){float n=sin(q.y*30.+Nn(q*vec2(7.,4.))*7.+q.x*5.);return mix(A,B,smoothstep(.1,.35,n));}if(k==10)return mix(A,B,smoothstep(.5,.53,Nn(q*vec2(8.,7.)+3.)));
if(k==11)return rbw(5.-floor(mod((q.y+3.)*15.,6.)));if(k==12)return mix(B,A,smoothstep(-.9,.5,q.y));
if(k==13){vec2 u=vec2(q.x,q.y-.36);float l=length(u),a=atan(u.y,u.x);return mix(rbw(floor((l*13.+a*.95+Nn(q*20.)*.8)+12.)),vec3(1.),.14+.2*Nn(q*34.));}
if(k==14){float n=Nn(q*5.),m=Nn(q*6.+9.);vec3 c=mix(vec3(.022,.012,.13),vec3(.5,.08,.62),smoothstep(.4,.85,n));c=mix(c,vec3(.03,.35,.72),smoothstep(.55,.95,m)*.8);vec2 u=q*26.,i=floor(u);float h=Hh(i);return c+vec3(1.)*aa(length(fract(u)-.5)-.12*h*step(.6,h),w*26.);}
if(k==22){vec2 u=q*62.;u.x+=mod(floor(u.y),2.)*.5;float h=Hh(floor(u)),e=smoothstep(.55,.35,length(fract(u)-.5)),tw=pow(.5+.5*sin(h*40.+q.x*30.+dot(normalize(cameraPosition-vWp),vec3(31.,23.,17.))),8.);return mix(A*.35,mix(A,h>.75?B:A*1.6,.6)+tw*vec3(1.1),mix(.6,e,step(w*62.,1.2)));}
if(k==23){float n=Nn(q*9.),m=Nn(q*11.+7.);vec3 c=mix(A,A*.45,step(.52,n));c=mix(c,A*.8+vec3(.09,.07,.04),step(.6,m));return mix(c,A*.16,step(.68,Nn(q*8.+21.)));}
if(k==24){vec2 u=q*vec2(6.,4.6),f=abs(fract(u)-.5);A=mix(A,B,aa(f.x+f.y-.42,w*7.));vec2 g=fract(u+.5);return mix(A,vec3(1.),aa(min(abs(g.x-g.y),abs(g.x+g.y-1.))-.015,w*7.)*.8);}
if(k==25)return mix(A,B,aa(abs(fract(q.y*5.2)-.5)-.25,w*5.2));
if(k==26){float n=Nn(q*vec2(200.,30.)),m=Nn(q*7.);return mix(A,B,.28*n)*(.82+.4*m)+vec3(.05)*smoothstep(.55,.9,m);}
if(k==27){vec2 u=q*vec2(34.,30.);float x=fract(u.x)-.5,y=fract(u.y+abs(x)*1.1);float e=smoothstep(0.,.25,y)*smoothstep(1.,.7,y)*smoothstep(.5,.36,abs(x));gH+=e*.006;return mix(mix(A,B,.55),A,mix(.65,e,step(w*34.,1.)));}
if(k==28){vec2 u=q*9.,f=abs(fract(vec2(u.x+u.y,u.x-u.y))-.5);float l=aa(min(f.x,f.y)-.02,w*9.);return A*(1.-.3*l);}
if(k==29)return mix(A,B,mix(.4,.5+.5*sin(q.x*330.),step(w*330.,2.)));
if(k==32){float n=Nn(vec2(q.x*13.,1.))*.22+Nn(vec2(q.x*31.,q.y*4.))*.1,y=q.y+.42;return mix(mix(vec3(1.,.75,.05),vec3(1.,.16,.01),smoothstep(0.,.75,y/n*.5)),A,aa(n-y,w));}
if(k==33){float n=Nn(q*4.)*.6+Nn(q*9.)*.4;return mix(A,vec3(1.),smoothstep(.48,.62,n)*.85);}
if(k==34){vec2 u=q*7.5;float r=floor(u.y);u.x+=mod(r,2.)*.5;vec2 id=vec2(floor(u.x),r),f=(fract(u)-.5)*2.5;float h=Hh(id+1.3),W=w*19.,a=atan(f.x,f.y)+h*6.,l=length(f);vec3 lf=vec3(.09,.32,.1);vec2 g=f-vec2(.62,-.5)*(h>.5?1.:-1.);A=mix(A,lf,aa(length(g*vec2(1.,2.)+g.yx*.6)-.3,W));A=mix(A,h>.66?vec3(1.,.72,.1):h>.33?B:vec3(1.,.35,.5),aa(l-(.42+.25*abs(cos(a*2.5))),W));return mix(A,vec3(1.,.85,.4),aa(l-.17,W));}
if(k==36){vec2 u=q*vec2(15.,15.);float r=floor(u.y);vec3 c=A;for(int i=0;i<2;i++){float y=r+float(i),x=u.x+mod(y,2.)*.5;vec2 f=vec2(fract(x)-.5,u.y-y-.35+float(0));float d=length(vec2(f.x,(u.y-(y+1.))*.95+.0));if(i==0&&d<.62){c=mix(B,A,smoothstep(.15,.6,d));c*=1.-.45*smoothstep(.5,.62,d);}}return c;}
return A;}
`;
const surfaced = (m, key, o = {}) => {
  m.customProgramCacheKey = () => key; m.onBeforeCompile = s => {
    s.uniforms.uT = U.time; s.uniforms.uN = U.night; s.uniforms.uSn = U.sn; s.uniforms.uSe = U.se; s.uniforms.uFd = U.fd; s.uniforms.uIs = U.isl; s.uniforms.uWet = U.wet; s.uniforms.uSc = SCAN; s.uniforms.uNz = NZ;
    s.vertexShader = 'uniform float uT;attribute vec4 aP;varying vec4 vQ;varying vec2 vU;varying vec3 vWp;\n' + (o.folk ? 'attribute vec4 aD,fA;varying vec4 vD,vM;varying float vM2;flat varying vec4 fA_;\n' : '') + s.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\n' + (o.folk ? 'vD=aD;fA_=fA;vM=vec4(0.);vM2=0.;\n#ifdef USE_SKINNING\nif(aD.w>.9)vD.xyz=normalMatrix*(skinMatrix*vec4(aD.xyz,0.)).xyz;\n{mat4 mx=getBoneMatrix(18.);vM=mx[0];vM2=mx[1].w;if(aP.z!=0.){vec3 lg=aP.z>0.?mx[1].xyz*aP.z:mx[2].xyz*-aP.z;transformed+=vec3(lg.x,lg.y-dot(lg.xz,lg.xz)*.7,lg.z);if(aP.z<0.){transformed.xz*=1.+mx[2].w*-aP.z;float sk=mx[3].x*smoothstep(0.,.18,-aP.z);if(sk>0.){float zz=transformed.z-mx[3].w,ky=transformed.y-mx[3].z,ka=mx[3].y*sk*smoothstep(.08,-.08,ky);zz*=1.-sk*(zz>0.?.55:.7)*(.25+.75*smoothstep(-.14,.04,ky));transformed.x*=1.-sk*.12;transformed.y=mx[3].z+ky*cos(ka)-zz*sin(ka);transformed.z=mx[3].w+ky*sin(ka)+zz*cos(ka);}}}}\n#endif\n' : '') + 'vQ=aP;vec3 un=objectNormal;vU.y=.37;\n#ifdef USE_INSTANCING\nun=mat3(instanceMatrix)*un;vU.y=fract(instanceMatrix[3][0]*.713+instanceMatrix[3][2]*.391);\n#endif\n#if defined(USE_INSTANCING_COLOR)&&defined(USE_COLOR)\nif(int(floor(aP.w+.002))==12)vColor.xyz=color.xyz;\n#endif\nvU.x=normalize(mat3(modelMatrix)*un).y;' + (o.sway ? '\n#ifdef USE_INSTANCING\nfloat ph=instanceMatrix[3][0]*.35+instanceMatrix[3][2]*.27;float am=position.y*position.y*.006;transformed.x+=sin(uT*1.5+ph)*am;transformed.z+=cos(uT*1.1+ph)*am*.6;transformed.y+=sin(uT*2.3+ph+position.x*2.)*.02*min(1.,position.y*.3);\n#endif' : '')).replace('#include <project_vertex>', '#include <project_vertex>\nvec4 wq=vec4(transformed,1.);\n#ifdef USE_INSTANCING\nwq=instanceMatrix*wq;\n#endif\nvWp=(modelMatrix*wq).xyz;');
    let f = s.fragmentShader; if (o.hair) f = f.replace('#include <map_fragment>', '{vec4 h1=texture2D(map,vUv),h2=textureLod(map,vUv,5.);diffuseColor*=vec4(mix(h2.rgb,h1.rgb,.1),h1.a);}'); f = f.replace('#include <color_fragment>', (o.folk ? 'vec3 pcl=vColor;if(vD.w>.002&&vD.w<.5)pcl=printC(int(vD.w*255.+.5),vQ.xy,vColor,vD.rgb);diffuseColor.rgb*=pcl;' : '#include <color_fragment>') + '\nfloat sfd=1.-smoothstep(16.,70.,length(vViewPosition));surf(diffuseColor.rgb,sfd);' + (o.folk ? 'if(vQ.w>9.9&&vQ.w<10.9){float fw=max(max(fwidth(vQ.x),fwidth(vQ.y)),1e-4);face(diffuseColor.rgb,vQ.xy,fw);}' : '') + (o.skin ? '' : 'seas(diffuseColor.rgb);')).replace('#include <roughnessmap_fragment>', '#include <roughnessmap_fragment>\nif(gRo>0.)roughnessFactor=gRo;').replace('#include <metalnessmap_fragment>', '#include <metalnessmap_fragment>\nif(gMe>0.)metalnessFactor=gMe;').replace('#include <normal_fragment_maps>', '#include <normal_fragment_maps>\nif(sfd>.02)normal=bumpN(-vViewPosition,normal,gH,faceDirection);');
    f = f.replace('#include <output_fragment>', `float rm=1.-max(dot(normal,normalize(vViewPosition)),0.);outgoingLight+=diffuseColor.rgb*mix(vec3(1.),vec3(1.,.93,.8),.6)*pow(rm,3.)*${(o.rim || .1).toFixed(2)}*(1.-uN*.6);${o.skin ? SKINL + 'outgoingLight+=diffuseColor.rgb*.55*smoothstep(.13,.01,dot(diffuseColor.rgb,vec3(.3,.6,.1)));' : ''}${o.folk ? TOONL : ''}if(uN>.02&&uIs.z>.5){vec2 lp=vWp.xz-uIs.xy;vec2 lq=vec2(clamp(floor((lp.x+72.)/24.),0.,5.)*24.-60.,clamp(floor((lp.y+41.6)/25.),0.,3.)*25.-29.1);vec3 ld=vec3(lq.x,5.1,lq.y)-vec3(lp.x,vWp.y,lp.y);float l2=dot(ld,ld);vec3 wn=inverseTransformDirection(normal,viewMatrix);outgoingLight+=diffuseColor.rgb*vec3(1.,.63,.27)*uN*2.6*max(.25+.75*dot(wn,ld/sqrt(l2)),0.)*exp(-l2*.05);vec3 cf=vec3(-16.-lp.x,3.2-vWp.y,61.-lp.y);float c2=dot(cf,cf);outgoingLight+=diffuseColor.rgb*vec3(1.,.5,.19)*uN*3.4*max(.3+.7*dot(wn,cf/sqrt(c2)),0.)*exp(-c2*.03);}\n#include <output_fragment>`);
    if (!o.skin) f = f.replace('#include <clipping_planes_fragment>', FADEM); else { s.uniforms.uMk = U.mk; f = 'uniform float uMk;\n' + f.replace('#include <output_fragment>', '#include <output_fragment>\nif(uMk>.5)gl_FragColor.a=0.;'); } if (o.sway) f = f.replace('#include <normal_fragment_begin>', '#include <normal_fragment_begin>\nif(floor(vQ.w+.002)==12.)normal*=faceDirection;'); s.fragmentShader = 'uniform float uN;\n' + FADE + (o.folk ? '#define FOLK\nvarying vec4 vD;\n' : '') + DETAIL + (o.folk ? PRNGL + FACEGL : '') + SEASF + f;
  }; return m;
};
const glassy = m => {
  m.customProgramCacheKey = () => 'glassy'; m.onBeforeCompile = s => {
    s.uniforms.uNz = NZ; s.uniforms.uN = U.night; s.uniforms.uT = U.time; s.uniforms.uFd = U.fd; s.vertexShader = 'attribute vec4 aP;varying vec4 vQ;varying vec3 oN,oP,oW;\n' + s.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\nvQ=aP;oN=normal;oW=mat3(modelMatrix)*normal;oP=(modelMatrix*vec4(position,1.)).xyz;'); s.uniforms.uOut = U.out; s.uniforms.uSk = U.sk; s.uniforms.uSz = U.sz;
    s.fragmentShader = FADE + 'uniform float uN,uT,uOut;uniform vec3 uSk,uSz;varying vec4 vQ;varying vec3 oN,oP,oW;\n' + NOISE + s.fragmentShader.replace('#include <clipping_planes_fragment>', FADEM).replace('#include <color_fragment>', `#include <color_fragment>
      vec3 wEm=vec3(0.);float wOn=0.;bool wt=oN.y>.985&&vColor.b>vColor.r*1.6;if(wt){vec3 v=Vv(oP.xz*1.5+vec2(sin(uT*.6+oP.z),uT*.35)*.35,.85);diffuseColor.rgb*=.8+.35*Nn(oP.xz*.8+uT*.3);diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.9,1.,1.),smoothstep(.09,.0,v.y)*.55);}
      else {${ROOMGL}{float k=vQ.x+vQ.y*.8;diffuseColor.rgb*=.62+.3*smoothstep(-1.,1.,vQ.y);diffuseColor.rgb+=vec3(.5,.56,.6)*(smoothstep(.1,.16,fract(k*.55+.2))*smoothstep(.34,.28,fract(k*.55+.2))*.6+smoothstep(.42,.45,fract(k*.55+.2))*smoothstep(.52,.49,fract(k*.55+.2))*.4)*(1.-uN);}}`)
      .replace('#include <emissivemap_fragment>', 'totalEmissiveRadiance+=wOn>.5?wEm:wt?diffuseColor.rgb*.18*(1.-uN*.4):mix(vColor*.1,vec3(1.,.62,.24)*(1.5+.35*sin(vQ.w*90.)),uN);');
  }; return m;
};

// ---------- the ground, drawn by a formula so streets and grass stay sharp however close you get ----------
const PZ0 = ['#8a7ad0', '#f0955a', '#f7d27a'];
const groundMat = th => {
  const T = THEMES[th], c = h => ({ value: new THREE.Color(h) }), m = new THREE.MeshStandardMaterial({ roughness: .92 }); const fm = th === 'farm'; if (fm) m.defines = { ...m.defines, FARM: 1 }; m.customProgramCacheKey = () => fm ? 'groundf' : 'ground'; const snow = th === 'snow', un = { ...(fm ? { uMk: { value: farmMask().t } } : {}), uL: { value: T.lay || 0 }, uRv: { value: T.rv || 0 }, gL: c(T.land), gS: c(T.sand), gP: c(T.path), gR: c(T.road), gV: c(T.pave), gQ: { value: T.cob || 0 }, mF1: c((T.fl || ['#ff8fc2', '#ffe26a'])[0]), mF2: c((T.fl || ['#ff8fc2', '#ffe26a'])[1]), pz1: c((T.pz || PZ0)[0]), pz2: c((T.pz || PZ0)[1]), pz3: c((T.pz || PZ0)[2]), rvA: c((T.riv || ['#37c8d6', '#0f86b0'])[0]), rvB: c((T.riv || ['#37c8d6', '#0f86b0'])[1]), gK: { value: snow ? .3 : th === 'desert' ? .5 : th === 'candy' ? .7 : 1 }, uN: U.night, uT: U.time, uW: U.wet, uR: U.rain, uC: U.cov, uSk: U.sk, uSz: U.sz, uSr: U.sr, uIs: U.isl, gF: { value: new THREE.Vector4(...GF[th]) }, uSc: SCAN, uNz: NZ };
  m.onBeforeCompile = s => {
    Object.assign(s.uniforms, un); s.vertexShader = 'varying vec3 vL;\n' + s.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\nvL=position;');
    s.fragmentShader = 'uniform vec3 gL,gS,gP,gR,gV,uSr,uIs;uniform vec4 gF;uniform float gK,gQ,uN,uT,uW,uR,uC;uniform vec3 uSk,uSz,mF1,mF2,rvA,rvB,pz1,pz2,pz3;varying vec3 vL;float gH=0.,gRo=.92,gE=0.,gPd=0.;vec3 gGl=vec3(0.);\n#ifdef FARM\n#define FM(x) x\nuniform sampler2D uMk;\n#else\n#define FM(x)\n#endif\n' + BENDGL + RIVERGL + NOISE + SCANGL + `
      float sg(vec2 p,vec4 s){vec2 a=p-s.xy,b=s.zw-s.xy;return length(a-b*clamp(dot(a,b)/dot(b,b),0.,1.));}
      vec3 clover(vec2 p,float s){vec2 n=floor(p*s),f=p*s-n;float b=-1.,r=0.,e=0.;for(int y=-1;y<2;y++)for(int x=-1;x<2;x++){vec2 g=vec2(x,y),h=H2(n+g),v=g+h-f;float k=Hh(n+g+5.1),l=length(v),a=atan(v.y,v.x),q=.42+.16*cos(3.*a+k*6.3)-l;if(q>0.&&k>b){b=k;r=q;e=smoothstep(0.,.3,l);}}return vec3(smoothstep(0.,.1,r),max(b,0.),e);}
      float R0p(vec2 p){return length(p-vec2(0.,19.5));}
      vec3 ground(vec2 p,float fd,float fw){
        float d=pow(pow(abs(p.x)/${IA}.,3.)+pow(abs(p.y)/${IB}.,3.),.3333),n1=Nn(p*.07),n2=Nn(p*.31),n3=Nn(p*2.3);vec3 c;vec2 pw=p;p.y-=bendZ(p);vec2 gx=dFdx(p),gy=dFdy(p);
        // grass
        float Fa=uSr.x*gF.x,Sp=uSr.y*gF.y,Sn=max(uSr.z*gF.z,gF.w);vec3 gC=mix(gL,vec3(.8,.5,.13),Fa*.62);gC=mix(gC,gC*vec3(.96,1.06,.95),Sp);vec3 lo=gC*mix(vec3(1.),vec3(.66,.68,.62),gK),hi=mix(gC*1.08,vec3(.5,.74,.16),.22*gK);c=mix(lo,hi,clamp(n1*.75+n2*.5-.12,0.,1.));
        vec2 ce=vec2(-60.+24.*clamp(floor((p.x+72.)/24.),0.,5.),-44.+25.*clamp(floor((p.y+55.)/25.),0.,3.)),y=abs(p-ce-vec2(0.,1.1))-vec2(6.6,6.1);float yd=length(max(y,0.))+min(max(y.x,y.y),0.)-.8;FM(yd=1e3;ce=vec2(9e3);)
        if(yd<0.){c=mix(hi,lo,.18+.3*smoothstep(.45,.55,abs(fract((p.x+p.y)*.28)*2.-1.)));c*=1.05;}c=mix(c,lo*.8,smoothstep(.16,.04,abs(yd+.05))*.7);
#ifdef LITE
        c*=.86+.28*Nn(p*vec2(3.1,2.3))+.14*(Nn(p*11.)-.5)*fd;
#else
        if(fd>.01){float ck=1.-smoothstep(.02,.16,fw);if(ck>0.){c*=.9+.2*Nn(p*vec2(3.1,2.3))+.12*(Nn(p*11.)-.5);vec3 a=clover(p,1.9),b=clover(p+9.3,2.9);vec3 k=mix(c*.66,c*(.84+.2*b.y),b.x);k=mix(k*.92,c*(.9+.3*a.y),a.x);k*=1.+.1*(a.z-.5)*a.x;if(a.y>.99-.13*Sp)k=mix(k,a.y>.95?vec3(1.,.95,.8):a.y>.9?vec3(1.,.5,.7):vec3(.75,.6,1.),a.x*gK*.85);c=mix(c,mix(c,k,gK*.5),ck);}}
#endif
        // wild flower meadows, away from the lawns
        if(yd>0.&&uL>.5){float mw=smoothstep(.5,.68,Nn(p*.045+uL*3.)*.65+Nn(p*.15)*.35)*(1.-Sn)*(1.-Fa*.6);if(mw>.01){
#ifdef LITE
vec3 a=clover(p+31.,1.5),b=vec3(0.);
#else
vec3 a=clover(p+31.,1.35),b=clover(p*1.1+77.,2.1);
#endif
float ck=1.-smoothstep(.03,.22,fw);vec3 f1=a.y>.66?mF1:a.y>.33?mF2:vec3(1.,.97,.9),f2=b.y>.5?mF2:mF1;vec3 av=mix(mF1,mF2,.5+.5*sin(p.x*.13+p.y*.09));c=mix(c,av,mw*.26*(1.-ck*.6));c=mix(c,f2*(.72+.4*b.z),b.x*step(.45,b.y)*mw*ck*.85);c=mix(c,f1*(.72+.4*a.z),a.x*step(.38,a.y)*mw*ck*.95);gGl+=av*mw*uN*.12*step(.38,a.y)*a.x;}}
        // sand
        float sa=smoothstep(.846,.856,d+(n3-.5)*.006)FM(*smoothstep(28.,58.,pw.y+n2*8.));if(sa>0.){vec3 s=gS*(.86+.12*n2+.08*n1);float r=sin(p.x*1.1+p.y*2.2+Nn(p*.5)*7.);s*=1.+.035*r;s*=1.-.13*fd*smoothstep(.72,.9,Nn(p*9.))*Nn(p*2.);s*=.96+.08*Hh(floor(p*34.))*fd;float w=smoothstep(.93,.965,d+(n2-.5)*.012);s=mix(s,s*vec3(.72,.66,.6),w);gRo=mix(.95,.35,w);c=mix(c,s,sa);gH=mix(gH,r*.02+Nn(p*7.)*.02,sa);}
        // streets
        float r=1e3;for(int i=0;i<4;i++)r=min(r,sg(p,vec4(-75.,-33.+25.*float(i),75.,-33.+25.*float(i)))-2.2);for(int i=-1;i<2;i++)r=min(r,sg(p,vec4(48.*float(i),-33.,48.*float(i),42.))-1.9);r=min(r,sg(p,vec4(-104.,17.,104.,17.))-2.2);r=min(r,sg(p,vec4(0.,-84.,0.,84.))-2.2);r=min(r,sg(p,vec4(-34.,42.,-34.,74.))-1.7);FM(r=1e3;)
        float fr=(n3-.5)*.16*fd,pv=smoothstep(1.62+fw,1.62-fw,r+fr)*(1.-sa);
        if(pv>0.){vec2 t=p/1.02;t.x+=mod(floor(t.y),2.)*.5;vec2 i=floor(t),f=min(fract(t),1.-fract(t));float j=smoothstep(.015,.05+fw,min(f.x,f.y)),k=Hh(i);vec3 v=gV*(.86+.14*k)*(.93+.1*n2)*(.95+.07*Nn(p*8.));v=mix(v,v*vec3(.98,.9,.94),step(.7,k));v=mix(mix(v,v*vec3(.66,.6,.68),fd*.8+.1),v,j);
          v=mix(v,gV*.97,smoothstep(.34+fw,.28,r));v*=1.-.32*smoothstep(.07,.0,abs(r-.33))*(.35+.65*fd);v=mix(v,gV*vec3(.62,.55,.62),smoothstep(.1+fw,.03,abs(r-1.56)));v*=1.-.26*smoothstep(.45,.75,Nn(p*.55+3.)*.7+Nn(p*2.1)*.3);{vec3 z=Vv(p*.7+Nn(p*2.3)*.3,.95);v*=1.-.38*fd*smoothstep(.02+fw*.5,.003,z.y)*step(.74,k);v*=1.-.3*fd*smoothstep(.62,.8,Nn(p*3.7+9.))*smoothstep(.7,1.5,r);v=mix(v,v*.62,fd*smoothstep(.05,.03,length(fract(p*.83)-.5+(H2(floor(p*.83))-.5)*.7))*step(.6,Hh(floor(p*.83)+2.)));}c=mix(c,v,pv);gH=mix(gH,j*.03*smoothstep(.05,.012,fw)+.14*smoothstep(-.02,.13,r)+.05*smoothstep(1.62,1.5,r),pv);gRo=mix(gRo,.8,pv);}
        float rd=smoothstep(fw,-fw,r)*(1.-sa);
        if(sa>.5&&r<1.){vec2 t=p*1.25;if(abs(p.x)>90.)t=t.yx;t.x+=mod(floor(t.y),2.)*.5;vec2 f=min(fract(t),1.-fract(t));float k=smoothstep(.05,.12+fw,min(f.x,f.y)+(n3-.5)*.05)*smoothstep(-.2,-.5,r)*step(.12,Hh(floor(t)+.5));vec3 v=gV*(.8+.2*Hh(floor(t)))*(.9+.14*Nn(p*7.));c=mix(c,v,k);gH=mix(gH,k*.05,k);}
        if(rd>0.){float gy=dot(gR,vec3(.3,.6,.1));vec3 v=mix(gR,gy*vec3(1.02,1.,1.07),.82)*(.86+.18*n1+.18*n2);float ag=Hh(floor(p*30.));v*=1.+fd*(.34*(Nn(p*24.)-.5)+.2*(ag-.5));v=mix(v,v*1.9,fd*step(.975,ag)*.6);v*=1.-.2*smoothstep(.5,.8,Nn(p*.5+20.));
          float zs=-8.+25.*clamp(floor((p.y+20.5)/25.),-1.,2.),ax=48.*clamp(floor((p.x+24.)/48.),-1.,1.),dz=abs(p.y-zs),dx=abs(p.x-ax);float ln=0.;{float wl=dz<2.2?dz:dx;v*=1.+.13*smoothstep(.45,.0,abs(wl-1.05))-.12*smoothstep(.35,.0,abs(wl-.1));vec3 cr=Vv(p*.42+Nn(p*1.7)*.35,.95);v*=1.-.3*fd*smoothstep(.014+fw*.4,.002,cr.y)*smoothstep(.66,.76,Nn(p*.16+9.));if(cr.z>.95)v*=.86;}v*=mix(.55,1.,smoothstep(.0,-.3,r+(n3-.5)*.15));
          if(dz<2.2){if(dx>3.4&&dx<5.4&&abs(p.x)<79.)ln=smoothstep(.05+fw,.0,abs(fract((p.y-zs)/.88)-.5)-.25)*step(dz,1.95);else if(dx>6.2)ln=smoothstep(.09+fw,.06,dz)*step(fract(p.x/3.),.55);}else if(dx<2.2)ln=smoothstep(.09+fw,.06,dx)*step(fract(p.y/3.),.55);
          v=mix(v,vec3(.92,.9,.86),ln*(.8+.12*Nn(p*5.)+.1*Nn(p*19.)));
          if(gQ>.5){float gg=.012*Nn(p*24.),rr=.7;vec2 al=dz<2.2?vec2(p.x,p.y-zs):vec2(p.y,p.x-ax);
            if(gQ<1.5){vec3 z=Vv(p*1.7,.85);float g=smoothstep(.02,.1+fw,z.y);v=mix(gR*vec3(.5,.47,.46),gR*(.78+.34*z.z)*(.93+.12*Nn(p*7.)),g);v*=.92+.12*n2;gg=g*.05;}
            else if(gQ<2.5){float q=sin(p.x*2.1+Nn(p*.9)*5.)*.5+.5;v=gR*(.84+.12*n2+.08*Nn(p*6.))*(1.-.06*q*fd);v*=1.-.1*smoothstep(.5,.0,abs(abs(al.y)-1.05))*Nn(p*1.3);}
            else if(gQ<3.5){vec2 t=mat2(.7071,-.7071,.7071,.7071)*al*1.25,i=floor(t);float hz=mod(i.x+i.y,2.);vec2 f=fract(t);vec2 e=hz>.5?vec2(f.x,fract(f.y*2.)*.5):vec2(fract(f.x*2.)*.5,f.y);vec2 id=i+(hz>.5?vec2(0.,step(.5,f.y)*.37):vec2(step(.5,f.x)*.37,0.));e=hz>.5?min(e,vec2(1.-e.x,.5-e.y)):min(e,vec2(.5-e.x,1.-e.y));float j=smoothstep(.02,.06+fw,min(e.x,e.y)),h=Hh(id+3.);v=mix(gR,gR*vec3(1.12,1.18,1.2),h)*(.84+.2*Nn(p*9.));v=mix(v,vec3(.96,.62,.5),step(.8,h)*.5);v=mix(vec3(.93,.84,.7)*.8,v,j);v=mix(v,gR*.98,smoothstep(.03,.12,fw));
              float ed=smoothstep(1.5-fw,1.5+fw,abs(al.y));float pk=smoothstep(.02,.05+fw,abs(fract(al.x*1.4)-.5)*-1.+.5);v=mix(v,mix(mix(vec3(.62,.52,.44),vec3(.84,.9,.88),smoothstep(.02,.09,fw)),vec3(.86,.93,.92),pk)*(.9+.12*Nn(p*vec2(3.,14.))),ed);gg=j*.045;
              vec2 m=vec2(mod(al.x,16.)-8.,al.y);float R1=length(m),A1=atan(m.y,m.x);if(R1<1.35&&dx>3.){vec3 k=vec3(.12,.66,.72);float fan=abs(fract(A1*8./6.2832)-.5)*2.;k=mix(k,vec3(1.,.93,.82),smoothstep(.35,.5,fan)*step(.35,R1)*step(R1,1.12));k=mix(k,vec3(1.,.75,.3),step(R1,.3));v=mix(v,k,smoothstep(1.32,1.3-fw,R1));}}
            else if(gQ<4.5){vec2 t=al*.62,i=floor(t),f=min(fract(t),1.-fract(t));float ck=mod(i.x+i.y,2.),j=smoothstep(.01,.05+fw,min(f.x,f.y));v=mix(vec3(1.,.93,.95),vec3(1.,.55,.72),ck)*(.92+.1*n2);v=mix(v*.72,v,j);gg=j*.05;vec2 q=p*3.2,qi=floor(q),qf=fract(q)-.5;float h=Hh(qi),an=h*40.;qf-=(H2(qi)-.5)*.5;qf=vec2(qf.x*cos(an)+qf.y*sin(an),-qf.x*sin(an)+qf.y*cos(an));float sp=smoothstep(.07+fw,.05,length(vec2(max(abs(qf.x)-.14,0.),qf.y)))*step(.62,h);vec3 sc=h<.72?vec3(1.,.82,.2):h<.81?vec3(.25,.78,.95):h<.9?vec3(.6,.4,.95):vec3(.35,.85,.5);v=mix(v,sc,sp*fd);
              vec2 m=vec2(mod(al.x,12.)-6.,al.y);float R1=length(m),A1=atan(m.y,m.x)+R1*1.6;if(R1<1.3&&dx>3.){vec3 k=mix(vec3(1.),vec3(.95,.18,.32),smoothstep(-.08,.08,sin(A1*6.)));v=mix(v,k,smoothstep(1.28,1.26-fw,R1));rr=.2;}rr=min(rr,.35);}
            else if(gQ<5.5){vec3 z=Vv(p*1.15,.9);float g=smoothstep(.02,.12+fw,z.y);v=mix(vec3(.93,.97,1.),mix(vec3(.62,.82,.95),vec3(.78,.92,1.),z.z)*(.9+.14*Nn(p*5.)),g);v+=step(.985,Hh(floor(p*28.)))*.5*fd;gg=g*.05;rr=mix(.8,.12,g);}
            else if(gQ<6.5){float rk=sin(al.y*14.+sin(al.x*.5)*1.4);v=vec3(.8,.735,.655)*(.88+.09*rk*fd+.1*Nn(p*16.));gg=rk*.012;vec2 t=vec2(al.x/1.9,al.y/2.5+.5);float ro=floor(t.x);vec2 q=vec2(fract(t.x)-.5+(Hh(vec2(ro,3.))-.5)*.16,(al.y+(mod(ro,2.)-.5)*.9)/1.9);float sl=pow(pow(abs(q.x)/.43,3.)+pow(abs(q.y)/.42,3.),.333)+(Nn(p*2.)-.5)*.12,k=smoothstep(1.,.95-fw,sl);v=mix(v,vec3(.45,.45,.5)*(.8+.3*Hh(vec2(ro,1.)))*(.86+.24*Nn(p*7.)),k);v=mix(v,vec3(.42,.6,.32),smoothstep(.11,.0,abs(sl-1.04))*.85*Nn(p*3.));gg=mix(gg,.06,k);vec2 pq=p*1.9,pc=floor(pq),pf=fract(pq)-.5-(H2(pc)-.5)*.5;float ph=Hh(pc),pa=ph*40.;pf=vec2(pf.x*cos(pa)+pf.y*sin(pa),pf.y*cos(pa)-pf.x*sin(pa));v=mix(v,mix(vec3(.93,.6,.71),vec3(.98,.8,.86),fract(ph*7.)),smoothstep(.2+fw,.14,length(pf*vec2(1.,1.7)))*step(.8-.35*smoothstep(.5,1.9,abs(al.y)),ph)*fd);}
            else if(gQ<7.5){vec2 t=al*.86,i=floor(t),f=fract(t)-.5;vec2 a=abs(f);float st=max(min(max(a.x,a.y),(a.x+a.y)*.7071),0.),dm=a.x+a.y;float s8=smoothstep(.345+fw,.33,max(max(a.x,a.y),dm*.7071)*step(0.,1.)),in8=smoothstep(.2+fw,.19,min(max(a.x,a.y),dm*.7071));vec3 c1=mix(vec3(.08,.5,.6),vec3(.1,.38,.66),Hh(i)),c2=vec3(1.,.93,.8);v=mix(c2,vec3(.93,.66,.32),smoothstep(.8-fw,.8,dm));v=mix(v,c1,smoothstep(.36+fw,.35,min(max(a.x,a.y)*1.25,dm*.88)));v=mix(v,vec3(1.,.8,.35),in8*step(.0,s8));v=mix(v,vec3(.98,.95,.88),smoothstep(.02+fw*.5,.005,abs(min(max(a.x,a.y)*1.25,dm*.88)-.355)));v=mix(v,v*.72,smoothstep(.02+fw,.0,.5-max(a.x,a.y))*.6);v*=.92+.1*Nn(p*6.);v=mix(v,gR*1.1,smoothstep(1.7-fw,1.7+fw,abs(al.y)));rr=.3;gg=.0;}
            else if(gQ<8.5){vec3 z=Vv(p*1.05,.85);float g=smoothstep(.03,.1+fw,z.y);v=mix(gR*vec3(.5,.42,.7),mix(vec3(.36,.3,.62),vec3(.56,.44,.78),z.z)*(.86+.24*Nn(p*6.)),g);float gl=(1.-smoothstep(.0,.07+fw,z.y))*(.55+.45*sin(uT*1.2+p.x*.5+p.y*.7));vec3 gc=mix(vec3(.35,.95,1.),vec3(1.,.5,.95),.5+.5*sin(p.x*.23+p.y*.31+uT*.3));v=mix(v,gc,gl*.45);gGl+=gc*gl*(.18+.9*uN)*rd;gg=g*.06;rr=.4;}
            else{float tr=smoothstep(.55,.1,abs(abs(al.y)-1.));v=mix(vec3(.62,.43,.26),vec3(.44,.29,.18),tr*.6)*(.8+.22*n2+.16*Nn(p*6.));vec3 z=Vv(p*2.6,.9);float pb=smoothstep(.3,.18,z.x)*step(.72,z.z);v=mix(v,vec3(.72,.69,.64)*(.8+.3*z.z),pb);v=mix(v,gL*.8,smoothstep(.62,.75,Nn(p*1.3+4.)*.7+Nn(p*5.)*.3)*smoothstep(.75,.2,abs(al.y))*.85);gg=pb*.05+Nn(p*7.)*.03;}
            gg*=smoothstep(.06,.015,fw);v*=1.-.13*smoothstep(.34,.0,abs(abs(al.y)-1.05))*(.5+.5*Nn(p*vec2(.7,.9)))*(gQ>8.5?0.:1.);v*=1.-.16*smoothstep(.5,.72,Nn(p*.33+6.)*.6+Nn(p*1.7)*.4);gH=mix(gH,gg,rd);c=mix(c,v,rd);gRo=mix(gRo,rr,rd);}else{c=mix(c,v,rd);gH=mix(gH,Nn(p*24.)*.012,rd);gRo=mix(gRo,.7,rd);}}
        if(rd>.5&&sa<.5&&gQ<8.5&&R0p(p)>10.6){float zs=-8.+25.*clamp(floor((p.y+20.5)/25.),-1.,2.),ax=48.*clamp(floor((p.x+24.)/48.),-1.,1.),dz=abs(p.y-zs),dx=abs(p.x-ax);vec2 al=dz<2.2?vec2(p.x+zs*3.,p.y-zs):vec2(p.y+ax,p.x-ax);bool cl=dz<2.2?dx>3.:true;if(cl){vec2 m=vec2(mod(al.x,29.)-14.5,al.y-.55);float l=length(m);if(l<.56){float a=atan(m.y,m.x),pt=step(.5,fract(m.x*7.))*step(.5,fract(m.y*7.)),rg=smoothstep(.02,.0,abs(l-.45))+smoothstep(.02,.0,abs(l-.3));vec3 k=vec3(.2,.2,.215)*(.8+.4*Nn(p*9.))+.08*pt;k*=1.-.5*rg;k=mix(k,vec3(.1),step(.49,l));c=mix(c,k,smoothstep(.56,.56-fw,l));gH=mix(gH,.02*pt+.02*step(l,.45),.9);gRo=.42;}
          vec2 q=vec2(mod(al.x+7.,14.5)-7.25,abs(al.y)-1.93);if(abs(q.x)<.42&&abs(q.y)<.15){float s=step(.45,fract(q.x*9.))*step(abs(q.y),.11)*step(abs(q.x),.38);c=mix(vec3(.25,.25,.27)*(.8+.4*Nn(p*11.)),vec3(.012),s);gH=-.03*s;gRo=.45;}}}
        // the path to each front door
        float k0=0.;vec2 q=p-ce;if(abs(q.x)<1.15&&q.y>3.6&&q.y<9.2&&r>1.5){vec2 t=vec2(q.x,q.y)/vec2(2.2,.92);float e=min(1.1-abs(q.x),min(fract(t.y),1.-fract(t.y))*.92-.05),k=smoothstep(0.,.05+fw,e+(n3-.5)*.05);vec3 v=gP*(.82+.16*Hh(vec2(floor(t.y),ce.x+ce.y)))*(.93+.1*Nn(p*9.));k0=k;c=mix(c,v,k);gH=mix(gH,k*.05,k);}
        // the plaza mosaic
        vec2 o=p-vec2(0.,19.5);float R0=length(o),A=atan(o.y,o.x);FM(R0=1e3;)if(R0<10.4){vec3 v=gV*.98;vec3 z=Vv(o*1.15,.85);float g=smoothstep(.03,.07+fw,z.y);
          if(R0>9.05&&R0<9.95){float k=A*9.7,b=smoothstep(.04,.1,min(fract(k),1.-fract(k)));float i=mod(floor(k+100.),3.);v=mix(v,i<1.?pz1:i<2.?mix(pz1,vec3(1.),.45):pz2,b);}
          else if(R0>6.3&&R0<8.8){v=mix(vec3(1.,.93,.84),mix(pz2,mix(pz2,vec3(1.,.95,.85),.45),z.z)*(.9+.14*n3),g);}
          else if(R0<6.3){float s=abs(fract(A*16./6.2832)-.5)*2.,pe=1.7*sqrt(max(0.,1.-s*s))+4.4,li=smoothstep(.1+fw,.03,abs(R0-pe));v=R0<pe?mix(pz3,mix(pz3,vec3(1.),.3),Nn(p*5.))*(.92+.1*Hh(floor(p*20.))):mix(pz1,mix(pz1,vec3(1.),.35),z.z);v=mix(v,vec3(1.,.95,.86),li);}
          v=mix(v,vec3(1.,.96,.9),smoothstep(.09+fw,.04,min(abs(R0-8.92),min(abs(R0-6.3),abs(R0-10.05)))));v*=mix(1.,.55,smoothstep(.1,.02,abs(R0-10.3)));c=mix(c,v,smoothstep(10.4,10.36-fw,R0));gH=mix(gH,g*.02,.8);gRo=.85;}
        // a stream from the waterfall down to the sea
        float rv=riverD(pw)+(Nn(pw*.6)-.5)*.7+(Nn(pw*2.2)-.5)*.22;if(rv<1.1){float bk=smoothstep(1.1,.35,rv);vec3 bc=mix(gS*.86,gR*.6+.2,Nn(pw*1.7)*.6);vec3 pz=Vv(pw*1.5,.85);bc=mix(bc*.6,bc*(.8+.35*pz.z),smoothstep(.03,.12+fw,pz.y));c=mix(c,bc,bk);gH=mix(gH,pz.y*.12,bk);float wt=smoothstep(.12+fw,-.06,rv);if(wt>0.){vec2 fl=riverF(pw);vec2 q=vec2(dot(pw,fl)-uT*1.7,dot(pw,vec2(-fl.y,fl.x)));vec3 w=mix(rvA,rvB,smoothstep(-.1,-1.5,rv));vec3 z1=Vv(q*vec2(.55,.9)+Nn(pw*.8)*.6,.95),z2=Vv(q*vec2(.8,1.5)+7.,.95);w+=vec3(.75,.95,.95)*(smoothstep(.1,.0,z1.y)*.4+smoothstep(.09,.0,z2.y)*.25)*(1.-uN*.6);w=mix(w,vec3(1.)*(1.-uN*.5),smoothstep(-.32,-.05,rv+(Nn(q*1.6)-.5)*.35)*.8);w=mix(w,vec3(1.)*(1.-uN*.5),smoothstep(.66,.8,Nn(q*vec2(.7,2.4)))*.5);c=mix(c,w,wt);gRo=mix(gRo,.08,wt);gPd=max(gPd,wt*.62);gGl+=rvA*wt*uN*(.1+.35*step(.97,Hh(floor(pw*2.5)+floor(uT*.7))));gH=mix(gH,Nn(q*2.)*.05,wt);}}
#ifdef FARM
        vec4 mk=texture2D(uMk,vec2(pw.x/286.+.5,pw.y/228.8+.5));float en=(Nn(pw*1.7)-.5)*.55+(Nn(pw*5.)-.5)*.35;float sw=smoothstep(.3,.7,mk.b+en*.5)*(1.-sa);c=mix(c,mix(c*vec3(.98,1.03,.9),vec3(.62,.6,.3),.1+.16*n2),sw*.8);
        float pt=smoothstep(.4,.62,mk.r+en*.62)*(1.-sa);if(pt>0.){float sf=Nn(pw*.7);vec3 v=mix(vec3(.6,.46,.31),vec3(.47,.345,.225),sf*.7+.3*Nn(pw*3.1));vec3 z=Vv(pw*2.9,.95);float pb=smoothstep(.34,.2,z.x)*step(.66,z.z);v=mix(v,vec3(.66,.61,.54)*(.72+.4*z.z),pb*.9*fd);v*=1.-.16*smoothstep(.4,.7,Nn(pw*vec2(.5,.45)+3.));v=mix(v,c*.9,smoothstep(.62,.8,Nn(pw*1.5+4.)*.65+Nn(pw*6.)*.35)*.75);c=mix(c,v,pt);gH=mix(gH,pb*.045+Nn(pw*8.)*.03+sf*.05,pt*fd);gRo=mix(gRo,.95,pt);rd=max(rd,pt);}
        float so=smoothstep(.35,.6,mk.g+en*.22)*(1.-sa);if(so>0.){vec3 v=mix(vec3(.46,.335,.215),vec3(.36,.255,.16),Nn(pw*1.1)*.7+.3*Nn(pw*4.));float k1=Nn(pw*5.3+Nn(pw*2.)*1.3),k2=Nn(pw*14.),fr=sin(pw.y*4.4+Nn(pw*.8)*2.2);v*=(.8+.24*k1+.16*k2)*(.95+.07*fr);v=mix(v,vec3(.66,.58,.33),smoothstep(.66,.78,Nn(pw*vec2(1.2,9.)+Nn(pw*2.)*2.))*.4);v=mix(v,c*.85,smoothstep(.6,.74,Nn(pw*.9+11.)*.6+Nn(pw*4.3)*.4)*.7);c=mix(c,v,so);gH=mix(gH,k1*.05+k2*.03+fr*.02,so*fd);gRo=mix(gRo,.96,so);rd=max(rd,so);}
        {float ld=length((pw-vec2(47.,45.))/vec2(12.,8.)),pd=length(pw-vec2(66.,-11.))/2.9;float mu=max(smoothstep(1.32,1.05,ld+en*.2),smoothstep(1.45,1.1,pd+en*.2));c=mix(c,vec3(.4,.32,.21)*(.75+.4*n3),mu);gRo=mix(gRo,.5,mu);}
#endif
        // stone and paving hold their color in full sun; grass stays a soft green instead of lime
        {float pvd=max(max(rd,pv),max(k0,step(R0,10.4)))*(1.-sa),l=dot(c,vec3(.3,.6,.1));c=mix(c,max(mix(vec3(l),c,1.22),0.)*(1.-.46*smoothstep(.2,.75,l)),pvd);c=mix(c*mix(vec3(1.),vec3(.8,.86,.84),step(gC.r,gC.g)*step(gC.b,gC.g)),c,max(pvd,sa));}
        // fallen leaves, petals and snow lie over everything
        float ds=1.-smoothstep(.1,.5,fw);if((Fa>.02||Sp>.02)&&ds>0.){float sc=Fa>.02?2.1:3.3;vec3 a=clover(p+3.7,sc),b=clover(p*1.07+11.,sc*1.3);float dn=(Fa>.02?Fa*.42:Sp*.17)*(1.-sa*.7)*smoothstep(.25,.85,Nn(p*.16+3.)*.65+Nn(p*.5+8.)*.35),u=a.x*step(1.-dn,a.y),u2=b.x*step(1.-dn*.8,b.y);float q=fract(a.y*37.),q2=fract(b.y*53.);
          vec3 l1=Fa>.02?(q<.35?vec3(.72,.12,.03):q<.7?vec3(.92,.36,.04):vec3(.98,.66,.1)):mix(vec3(1.,.6,.75),vec3(1.,.85,.92),q),l2=Fa>.02?(q2<.35?vec3(.62,.2,.05):q2<.7?vec3(.95,.5,.06):vec3(.85,.16,.05)):mix(vec3(1.,.68,.8),vec3(1.),q2);c=mix(c,l2*(.8+.3*b.z),u2*ds);c=mix(c,l1*(.8+.3*a.z),u*ds);gH=mix(gH,.04,max(u,u2)*ds);}
        if(Sn>.01){float nn=Nn(p*.55)*.6+Nn(p*1.9)*.4,cl=rd*(.3+.74*smoothstep(-.15,-.75,r))+pv*.86*(1.-rd)+sa*.3;if(R0<10.4)cl=.99;if(abs(p.x-ce.x)<1.1&&p.y-ce.y>3.6&&p.y-ce.y<9.2)cl=max(cl,.98);float k=smoothstep(.0,.22,Sn*(1.18-cl*1.05)-(1.-nn)*.42*(cl>.05?1.:.25)*(1.4-Sn)-.02);vec3 w=vec3(.7,.775,.88)*(.86+.12*n2+.08*nn);w+=vec3(.5)*step(.992,Hh(floor(p*26.)))*fd;w=mix(w,w*vec3(.8,.87,1.),smoothstep(.5,.2,nn)*.5);c=mix(c,w,k);gH=mix(gH,nn*.09+Nn(p*6.)*.01,k);gRo=mix(gRo,.8,k);}
        if(fd>.12){float hr=max(rd,pv*.9),wt=max(gPd,0.),l=k0>.5||R0<10.4?0.:sa>.5&&rd<.5?7.:hr>.5?(gQ>8.5?9.:gQ<.5?8.:0.):Sn>.55?0.:6.;float sc=l==7.?.16:l==6.?.3:l==9.?.3:.34;float L=scan(l,p*sc,gx*sc,gy*sc,(l==6.?.7:l==7.?1.4:1.2)*fd*(1.-wt)/sc,(l==6.?.75:.95)*fd*(1.-wt));c*=L;}
        if(uW>.01){float hd=max(max(rd,pv),max(k0,step(R0,10.3)));c*=mix(1.,mix(.8,.6,hd),uW);float pm=smoothstep(.57,.63,Nn(p*.24+vec2(5.,0.)))*hd*(1.-sa)*smoothstep(.15,.6,uW);gRo=mix(gRo,mix(gRo,.26,hd),uW);
          if(pm>.01){c=mix(c,c*.42,pm);gRo=mix(gRo,.035,pm);gPd=pm;gH=mix(gH,0.,pm);if(uR>.02&&fd>.05){vec2 q=p*1.35,i=floor(q),f=fract(q)-.5;float k=fract(uT*1.1+Hh(i)*7.),l=length(f+(H2(i)-.5)*.4);gPd+=smoothstep(.05,.0,abs(l-k*.42))*(1.-k)*uR*pm*.9;}}}
        if(uN<.98){vec2 q=p*.021+uT*vec2(.0125,.0045);float cs=smoothstep(.5,.66,Nn(q)*.62+Nn(q*2.3+4.)*.38);c*=1.-(1.-uN)*(.24*cs*(1.-uC*.6)+.16*smoothstep(.6,.95,uC));}
        vec2 lp=vec2(p.x-ce.x,p.y-(-33.+25.*clamp(floor((p.y-3.9+45.5)/25.),0.,3.))-3.9);gE=exp(-dot(lp,lp)*.11);lp=p-vec2(-16.,61.);gE+=uIs.z*1.3*exp(-dot(lp,lp)*.03);
        return c;}
      ` + s.fragmentShader.replace('#include <map_fragment>', 'float gd=length(vViewPosition),fd=1.-smoothstep(26.,95.,gd);diffuseColor.rgb=ground(vL.xz,fd,min(.3,fwidth(vL.x)+fwidth(vL.z)));diffuseColor.rgb*=mix(.7,1.,smoothstep(-.7,.9,vL.y));')
      .replace('#include <roughnessmap_fragment>', '#include <roughnessmap_fragment>\nroughnessFactor=gRo;').replace('#include <normal_fragment_maps>', '#include <normal_fragment_maps>\nif(fd>.02){vec3 gn=normal,bn=bumpN(-vViewPosition,normal,gH*fd,faceDirection);normal=normalize(gn+(bn-gn)*min(1.,.62/max(length(bn-gn),1e-4)));}').replace('#include <emissivemap_fragment>', 'totalEmissiveRadiance+=diffuseColor.rgb*vec3(1.,.66,.28)*gE*uN*1.5+gGl;').replace('#include <output_fragment>', `if(gPd>.01){vec3 V=normalize(vViewPosition),Nw=normalize(vec3((Nn(vL.xz*1.7+uT*.5)-.5)*.1,1.,(Nn(vL.xz*1.7-uT*.45+7.)-.5)*.1)),R=reflect(-inverseTransformDirection(V,viewMatrix),Nw);R.y=abs(R.y);vec3 sr=mix(uSk*1.1,uSz*vec3(.62,.8,.95),pow(R.y,.6));float cl=smoothstep(.45,.7,Nn(R.xz/(R.y+.25)*1.4+uT*.01)*.7+Nn(R.xz/(R.y+.25)*3.2)*.3);sr=mix(sr,vec3(1.05)*(1.-uN*.8),cl*.5);float F=.22+.7*pow(1.-R.y,3.);outgoingLight=mix(outgoingLight,sr,min(gPd,1.)*F)+max(gPd-1.,0.)*.35;}\n#include <output_fragment>`);
  }; return m;
};
