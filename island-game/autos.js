// The cars of the town: chubby toy cars made in Blender (makers/blend/cars.py). cars.js makes them drive. len is half their length, w the wheels [x, front, back].
const CARC = ['#f0433a', '#ffb51f', '#12b3c4', '#8a5be0', '#3fb56a', '#ff7fb0', '#2f74e0', '#ff8a3c'];
const sideSign = (b, t, x, y, z, w, h, bg, fg) => [-1, 1].forEach(s => b.sign(t, s * x, y, z, w, h, bg, fg, { ry: s * PI / 2 }));
const CARS = {
  fam: { len: 2.35, w: [.86, 1.42, -1.42], f(b, c) { b.fm('car_fam', c); } }, // open, so everybody can see the family
  mini: { len: 2.0, w: [.735, 1.22, -1.2], f(b, c) { b.fm('car_mini', c); driver3(b, .4, .72, .42, 1); } },
  taxi: { len: 2.0, w: [.735, 1.22, -1.2], f(b) { b.fm('car_taxi', '#ffb51f'); driver3(b, .4, .72, .42, 2); [0, PI].forEach(a => b.sign('TAXI', 0, 1.96, -.24 + (a ? -.153 : .153), .5, .15, '#ffc52e', '#3b3654', { ry: a })); } },
  flower: { len: 2.35, w: [.83, 1.5, -1.42], f(b) { b.fm('car_flower', '#35b98f'); driver3(b, .4, .92, .78, 3); sideSign(b, 'FLOWERS', 1.1, 1.09, -.9, 1.1, .26, '#fff1dc', '#d8487f'); } },
  ice: { len: 2.35, w: [.83, 1.5, -1.42], f(b) { b.fm('car_ice', '#ff6fa3'); driver3(b, .4, .92, .78, 0); sideSign(b, 'ICE CREAM', 1.1, .98, -.86, 1.2, .24, '#fff1dc', '#d8487f'); } }, // with its counter open
  bus: { len: 3.15, w: [.86, 2.1, -1.85], f(b) { b.fm('car_bus', '#ffb51f'); driver3(b, .45, 1.1, .98, 2); sideSign(b, 'SCHOOL BUS', 1.14, .95, -.3, 2.0, .28, '#fff1dc', '#3b3654'); } },
  fire: { len: 3.0, w: [.87, 1.9, -1.6], f(b) { b.fm('car_fire', '#f0382f'); driver3(b, .45, 1.1, 1.7, 1); sideSign(b, 'FIRE', 1.125, 1.0, 1.1, .7, .26, '#fff1dc', '#d62a2a'); } },
};
T3.cwheel = b => b.fm('car_wheel');
// somebody at the wheel, with a round toy head
function driver3(b, x, y, z, i = 0) {
  const sk = ['#f3c6a0', '#8a5636', '#c98a60', '#ffd9b8'][i % 4], top = ['#19b5c9', '#ff7f50', '#8a5be0', '#5fc36a'][i % 4], hr = ['#5a3320', '#1d1412', '#8a4a2a', '#f0b84d'][i % 4];
  b.ball(x, y + .24, z - .04, .24, top, 1, 1.2, .8, { t: 3 }); b.ball(x, y + .66, z, .25, sk, 1, .94, .96, { t: 0 }); b.ball(x, y + .73, z - .045, .265, hr, 1, .92, .95, { t: 0 });
  [-1, 1].forEach(s => { b.ball(x + s * .09, y + .64, z + .232, .03, '#2c2740', .8, 1.3, .5, { t: 11 }); b.ball(x + s * .145, y + .57, z + .205, .035, '#ff8fa3', 1.2, .8, .4, { t: 0 }); });
}
