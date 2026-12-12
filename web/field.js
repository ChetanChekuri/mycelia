// A small additive point renderer. All shapes share the same material
// coordinates, so a point on the nucleus can travel to a page, helix or
// signal and come back. No frame history is needed to reverse the sequence.
const TAU = Math.PI * 2;
const clamp = x => Math.min(1, Math.max(0, x));
const mix = (a,b,u) => a+(b-a)*u;
function ease(a,b,t) {
  const u = clamp((t-a)/(b-a));
  return u*u*(3-2*u);
}
function randomStream(seed) {
  return () => (seed=seed*16807%2147483647)/2147483647;
}

class ParticleLens {
  constructor() {
    this.buffers = new Map();
    this.n = 94000;
    this.points = new Float32Array(this.n*8);
    const rand = randomStream(941);
    // Particles sit on translucent membranes and a family of filaments
    // that follow the curvature of the membrane.
    for (let i=0; i<this.n; i++) {
      const band = rand();
      const u = rand(), v = rand();
      const lat = Math.asin(2*v-1);
      const ring = band < .62;
      const y = ring ? Math.round(lat*32)/32 + (rand()-.5)*.004 : lat;
      const radius = band>.95 ? .8+rand()**2*.64 : band>.82 ? .987+.018*rand() : .97+rand()*.03;
      const jitter = rand();
      this.points.set([
        u*TAU, y, radius, jitter,
        band>.95 ? .04+rand()**8*3.4 : .055+rand()**7*.86,
        band>.82 && band<=.95 ? .15 : 1,
        rand(),rand()
      ],i*8);
    }
    this.maps = [
      [[1,24,74],[15,128,248],[85,205,255],[206,238,255],[255,255,255]],
      [[3,30,54],[4,119,152],[26,223,216],[172,251,241],[243,255,255]],
      [[26,7,76],[92,41,224],[151,111,255],[220,192,255],[255,248,255]],
      [[62,25,5],[196,78,16],[255,149,47],[255,216,138],[255,255,251]]
    ].map(stops=>{
      const map = new Uint32Array(4096);
      const color = new Uint8ClampedArray(4);
      const word = new Uint32Array(color.buffer);
      for (let i=1;i<map.length;i++) {
        const f = Math.min(3.999, Math.log(1+i*.0085)*1.49);
        const j = Math.floor(f);
        for (let k=0;k<3;k++) color[k] = mix(stops[j][k],stops[j+1][k],f-j);
        color[3] = 255*clamp(i/31);
        map[i]=word[0];
      }
      return map;
    });
    // A table keeps the trigonometric surface evaluation inexpensive on phones.
    this.sin = Float32Array.from({length:8192},(_,i)=>Math.sin(i*TAU/8192));
  }

  resize(size) {
    // The split and reunion shots alternate between two resolutions every frame.
    if (!this.buffers.has(size)) {
      const surface=document.createElement('canvas');
      surface.width=surface.height=size;
      const ctx=surface.getContext('2d');
      const image=ctx.createImageData(size,size);
      this.buffers.set(size,{
        surface,ctx,image,pixels:new Uint32Array(image.data.buffer),flux:new Float32Array(size*size)
      });
    }
    this.buffer=this.buffers.get(size);
  }

  // Plot a perspective projection into the light accumulation buffer.
  render({clock,turn,tilt,shape,amount,voice,score,profile,quality}) {
    const {surface,ctx,image,pixels,flux}=this.buffer;
    const s = surface.width;
    const points = this.points;
    const count = Math.round(this.n*quality);
    const gain = s*s/count * 14.5;
    const table = this.sin;
    const sin = a => table[(a*1303.7973)&8191];
    const cos = a => table[(a*1303.7973+2048)&8191];
    const az = turn + clock*.19;
    const el = tilt + .27*sin(clock*.29);
    const cy = cos(az), sy = sin(az), cx = cos(el), sx = sin(el);
    const roll = -.43+.15*cos(clock*.33);
    const cz = cos(roll), sz = sin(roll);
    const twist = clock*.43;
    const mid = s*.5, zoom = s*.348;
    flux.fill(0);
    for (let i=0; i<count*8; i+=8) {
      const lon = points[i], lat = points[i+1], u=lon/TAU;
      const seed = points[i+3], p = points[i+6], q = points[i+7];
      // Travelling waves on a curled spherical sheet. A second, quieter
      // outer sheet preserves the silhouette and refracts the inner one.
      const amp = points[i+5];
      const v = sin(lat);
      const a = lon+1.25*sin(2.6*lat+twist*.67) + twist*.16;
      const w = cos(lat);
      const fold = sin(a*3+v*4+twist)+.54*cos(5*a-v*7-twist*1.4)+.31*sin(8*a+4*v+twist);
      const ripple = sin(a*2+twist*1.7+v*6);
      const b = lat+amp*w*(.24*fold+.215*ripple);
      const base = points[i+2];
      const radius = base*(1+amp*(-.08+.063*sin(4*b+twist+fold)+.029*ripple*w)
        +voice*.08*sin(a*10+clock*4)*w);
      const radial = cos(b)*radius;
      const x = cos(a)*radial, y=sin(b)*radius, z=sin(a)*radial;
      const rx=x*cy-z*sy, rz=x*sy+z*cy;
      const ry=y*cx-rz*sx;
      let X=rx*cz-ry*sz, Y=rx*sz+ry*cz, Z=y*sx+rz*cx;
      let weight = points[i+4]*(1.15+.75*Z)*(.78+.35*sin(5*b+2*a+clock*.61));
      if (amount>0) {
        let ax,ay,az;
        const spin = clock*.37+turn;
        if (shape===0) {
          // Three curved sheets. Their corners lift at different times.
          const page=Math.floor(p*3)-1;
          const row=Math.floor((v+1)*39)/39-1;
          const h=sin(spin+page*.75+u*3.6+v*.8);
          const ax0=(u-.5)*1.8, az0=row*.73;
          ax=ax0*cos(spin*.6)-az0*sin(spin*.6);
          az=ax0*sin(spin*.6)+az0*cos(spin*.6);
          ay=page*.36+az*.46+.13*h-.06;
          az*=.76;
          weight*=.5+1.2*Math.abs(row);
        } else if (shape===1) {
          // Two winding strands connected by regularly spaced cross-links.
          const bridge=seed<.27;
          const height=bridge ? Math.round(v*13)/13 : v;
          const angle=height*4.95+spin*1.75;
          const d=bridge ? p-.5 : (p>.5?1:-1)*(.44+.06*cos(q*TAU));
          const tx=d*sin(angle);
          ax=tx*.82+height*.68;
          ay=height*.84-tx*.57;
          az=d*cos(angle)+.038*sin(q*TAU);
          weight*=bridge?.3:1.1;
        } else if (shape===2) {
          // Offset traces from a clinical-record timeline.
          const lane=Math.floor(p*45)/45-.5;
          const f=2*u-1;
          const beat=(f+.18*lane-.28*sin(spin)) * 7;
          const wave=Math.exp(-beat*beat*.72)*sin(beat*2.6);
          ax=f+.22*lane;
          ay=wave*.84+.09*sin(f*6+spin)+lane*.78;
          az=lane;
          weight*=.73;
        } else {
          // Independent orbital scans contract into the review nucleus.
          const ring = (i/8)%3;
          const h=clock*.47 + ring*2.09 + turn;
          const r=.93+.06*sin(lon*3+clock)+seed*.05;
          ax=cos(lon)*r;
          ay=sin(lon)*r*cos(h);
          az=sin(lon)*r*sin(h);
          const angle=ring*1.047;
          const t=ax;
          ax=t*cos(angle)-ay*sin(angle);
          ay=t*sin(angle)+ay*cos(angle);
          if (p<.48) { ax=.52*X; ay=.52*Y; az=.52*Z; }
          weight*=.63;
        }
        const scatter = amount*(1-amount)*.96;
        X=mix(X,ax,amount)+scatter*(q-.5);
        Y=mix(Y,ay,amount)+scatter*(seed-.5);
        Z=mix(Z,az,amount);
      }
      const scale = zoom*4.8/(4.8-Z);
      const px = mid+scale*X, py=mid+scale*Y;
      const ix=px|0, iy=py|0;
      if (ix<1 || iy<1 || ix>=s-2 || iy>=s-2) continue;
      const dx=px-ix, dy=py-iy, k=iy*s+ix;
      const intensity=weight*gain*score;
      flux[k] += intensity*(1-dx)*(1-dy);
      flux[k+1] += intensity*dx*(1-dy);
      flux[k+s] += intensity*(1-dx)*dy;
      flux[k+s+1] += intensity*dx*dy;
    }
    const map=this.maps[profile];
    for (let i=0; i<pixels.length;i++) pixels[i]=map[Math.min(4095,flux[i]|0)];
    ctx.putImageData(image,0,0);
    return surface;
  }
}
