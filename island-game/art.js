// Colours, clothes lists, buildings, furniture names, and the small flat pictures used in menus and mini games.
const mix = (a, b, t) => {
  const p = h => [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16)), x = p(a), y = p(b);
  return '#' + x.map((v, i) => Math.round(v + (y[i] - v) * t).toString(16).padStart(2, '0')).join('');
};
const dk = (c, t = .2) => mix(c, '#2b1b4d', t), lt = (c, t = .35) => mix(c, '#ffffff', t);

const SKINS = ['#ffe3cf', '#f9cfae', '#eab68c', '#d1956a', '#b0744b', '#8a5534', '#643a24', '#47281a'];
const HAIRC = ['#2a1c1c', '#5a3420', '#9a5b2c', '#d9a044', '#f4d27a', '#c8452e', '#ff7fb0', '#7a5be0', '#2f9fd8', '#37b57a', '#e8e6ea'];
const EYEC = ['#4a2c1a', '#2b1d1d', '#2f7fc4', '#3c9a5f', '#8a6a2c', '#7a5bd0'];
const CLOTHC = ['#ff5a4e', '#ff9f2e', '#ffd23f', '#4cc46a', '#19b5c9', '#3d6fe0', '#8a5be0', '#ff7fb5', '#ffffff', '#3b3553', '#a4744a', '#a9e3d2'];
const HAIRS = ['short', 'side', 'spiky', 'buzz', 'curly', 'afro', 'bob', 'long', 'wavy', 'ponytail', 'pigtails', 'bun', 'braids', 'scarf', 'bald'];
const OUTFITS = ['tee', 'stripes', 'star', 'hoodie', 'overalls', 'dress', 'flowers', 'jacket', 'sport', 'suit', 'gown', 'pajamas', 'polo', 'poloskirt', 'blazer', 'blazerskirt'];
const HATS = ['none', 'cap', 'beanie', 'bow', 'flower', 'crown', 'headphones', 'party', 'sunhat', 'santa', 'antlers', 'witch', 'catears', 'pumpkin', 'bunny', 'hearts', 'clover', 'stars', 'feathers', 'petals', 'elfhat', 'wizard', 'horn', 'grad'];
const WINGS = ['none', 'fairy', 'butterfly', 'angel', 'dragon'], EARS = ['none', 'elf'], WINGC = ['#a9e3ff', '#ffb3d9', '#d9b8ff', '#ffd23f', '#9fe8b8', '#ff8a6a', '#ffffff', '#5b4bd0'];
const GLASSES = ['none', 'round', 'square', 'sun'];
const EYES = ['dot', 'bright', 'happy', 'sleepy', 'sparkle'];
const MOUTHS = ['smile', 'grin', 'small', 'cat', 'open'];
const stage = a => a < 3 ? 'Baby' : a < 13 ? 'Kid' : a < 20 ? 'Teen' : a < 60 ? 'Grown-up' : 'Elder';

// n: name, home: people can live there, cost in coins, c: first colour
const BUILD = {
  cottage: { n: 'Cottage', home: 1, cost: 100, c: '#ffe3a3' }, tall: { n: 'Big house', home: 1, cost: 180, c: '#ffb3a7' }, modern: { n: 'Modern house', home: 1, cost: 220, c: '#f7f4ef' }, castle: { n: 'Castle', home: 1, cost: 400, c: '#d9c8f5' },
  grocery: { n: 'Grocery store', cost: 100, c: '#4cc46a' }, library: { n: 'Library', cost: 100, c: '#f1e3c6' }, post: { n: 'Post office', cost: 100, c: '#ff5a4e' }, cafe: { n: 'Café', cost: 100, c: '#c98a5a' }, clothes: { n: 'Clothes shop', cost: 100, c: '#ff7fb5' }, toys: { n: 'Toy shop', cost: 100, c: '#19b5c9' }, arcade: { n: 'Arcade', cost: 140, c: '#6a4fd0' },
  park: { n: 'Park', cost: 60, c: '#ff9f2e' }, wedding: { n: 'Wedding garden', cost: 120, c: '#ffffff' }, clinic: { n: 'Clinic', cost: 120, c: '#e9fbff' },
  beach: { n: 'Beach hut', home: 1, cost: 150, c: '#a9e3f0' },
  treehouse: { n: 'Treehouse', home: 1, cost: 200, c: '#ffe3a3' },
  mushroom: { n: 'Mushroom house', home: 1, cost: 200, c: '#ff5a5f' },
  farm: { n: 'Farmhouse', home: 1, cost: 180, c: '#fff3d6' },
  townhouse: { n: 'Town houses', home: 1, cost: 220, c: '#ffb3c9' },
  igloo: { n: 'Igloo', home: 1, cost: 160, c: '#eaf6ff' },
  mansion: { n: 'Mansion', home: 1, cost: 450, c: '#fff0dc' },
  bakery: { n: 'Bakery', cost: 100, c: '#ffb36b' },
  icecream: { n: 'Ice cream shop', cost: 100, c: '#7fd8e8' },
  pizza: { n: 'Pizza place', cost: 110, c: '#e8553f' },
  flowers: { n: 'Flower shop', cost: 90, c: '#5cc06d' },
  salon: { n: 'Hair salon', cost: 110, c: '#b07be8' },
  pets: { n: 'Pet shop', cost: 120, c: '#ff9f2e' },
  furniture: { n: 'Home store', cost: 110, c: '#3d6fe0' },
  cinema: { n: 'Movie theater', cost: 160, c: '#8a3fb0' },
  pool: { n: 'Swimming pool', cost: 130, c: '#19b5c9' },
  stage: { n: 'Music stage', cost: 140, c: '#ff5a9e' },
  garden: { n: 'Vegetable garden', cost: 70, c: '#ff5a4e' }
};



const THEMES = {
  sunny: { pz: ['#2fb5c4', '#ff9a7a', '#ffe0a8'], bench: '#ffffff', rv: 1, fl: ['#ff7fae', '#ffd84f'], riv: ['#3fd6d8', '#0f93b8'], lay: 1, cob: 3, n: 'Sunny beach', sky: ['#5cc9f2', '#d6f4fb'], sea: ['#19b5c9', '#0b8fb0'], sand: '#ffe6a6', land: '#84c65c', path: '#f7dfa8', road: '#d9a27c', pave: '#fbe6c8', tree: 'palm' },
  forest: { pz: ['#6f9a4a', '#a8794c', '#d9c07a'], bench: '#c9a27a', rv: 1, fl: ['#9a7bff', '#f4f0ff'], riv: ['#3cc3b4', '#16748c'], lay: 2, cob: 9, n: 'Green forest', sky: ['#7cc8ee', '#e6f8e0'], sea: ['#2aa3c4', '#17789f'], sand: '#ecd7a0', land: '#5fb055', path: '#e6cf9c', road: '#a97a4e', pave: '#cbbf9c', tree: 'round' },
  snow: { pz: ['#5f93cf', '#b9d9f2', '#eef7ff'], bench: '#b9c6e0', rv: 1, fl: ['#9fc8ff', '#ffffff'], riv: ['#a9e6ff', '#5fb0e6'], lay: 3, cob: 5, n: 'Snowy peak', sky: ['#7fb2e8', '#eaf4ff'], sea: ['#4f9fd2', '#2f73ae'], sand: '#cfe2f2', land: '#f7fbff', path: '#c9d9ea', road: '#bcd3e8', pave: '#e6eef9', tree: 'pine' },
  candy: { pz: ['#ff7ab0', '#7fdcec', '#fff0c0'], bench: '#ffb8d6', rv: 1, fl: ['#ff5fa2', '#8fe9ff'], riv: ['#9a5a3a', '#5f3222'], lay: 4, cob: 4, n: 'Candy land', sky: ['#8fb4ff', '#ffd3ea'], sea: ['#7bd6e8', '#46aecb'], sand: '#fff0dc', land: '#ffc1dc', path: '#fff3c4', road: '#ff9cc4', pave: '#ffe3ee', tree: 'candy' },
  blossom: { pz: ['#c2473f', '#8f9a90', '#f7e6d6'], bench: '#d98a7a', rv: 1, fl: ['#ff9ac5', '#ffffff'], riv: ['#5ad0c8', '#2a8fa6'], lay: 5, cob: 6, n: 'Blossom hill', sky: ['#8fcdf5', '#ffe3ee'], sea: ['#39adc9', '#1f83aa'], sand: '#f8e2c0', land: '#a0cc6c', path: '#f6e3c5', road: '#e6ddd0', pave: '#d6cfc4', tree: 'blossom' },
  desert: { pz: ['#1c8fa0', '#e2743c', '#ffd98a'], bench: '#e8c08a', rv: 1, fl: ['#ff7a4a', '#ffd23f'], riv: ['#22cfc0', '#0c8f98'], lay: 6, cob: 7, n: 'Desert oasis', sky: ['#55b9e6', '#ffe7bd'], sea: ['#1fb7b5', '#0e8c94'], sand: '#ffe0a0', land: '#f3c06e', path: '#ffe9bd', road: '#d98f5a', pave: '#f5dcae', tree: 'cactus' }
};

// a paler color made rich, for the walls and floors of a room
const rich = (q, s = 1.35, l = .84) => { const c = new THREE.Color(q), h = {}; c.getHSL(h); const w = h.h > .05 && h.h < .2 && h.l > .7; /* cream turns to warm apricot, not to mustard */ return '#' + c.setHSL(w ? h.h * .5 + .035 : h.h, Math.min(1, h.s * s), Math.min(w ? .77 : .78, h.l * (w ? .88 : l))).getHexString(); };
{ // deep, rich colors everywhere: a blue sky, a bluer sea, juicy grass and warm sand
  const c = new THREE.Color(), h = {}, deep = (q, s, l, hue, k = 0) => { c.set(q).getHSL(h); let d = hue == null ? 0 : hue - h.h; return '#' + c.setHSL(h.h + d * k, Math.min(1, h.s < .05 ? h.s : h.s * s + .04), h.l * l).getHexString(); };
  for (const k in THEMES) { const T = THEMES[k], cold = k === 'snow'; T.sky = [deep(T.sky[0], 1.15, .8, .575, k === 'candy' ? .2 : .6), deep(T.sky[1], 1.2, .86, .54, k === 'sunny' || cold ? .5 : 0)]; T.sea = [deep(T.sea[0], 1.25, .98, .545, .7), deep(T.sea[1], 1.3, .95, .59, .75)]; T.riv = k === 'candy' ? T.riv : [deep(T.riv[0], 1.2, .92, .54, .5), deep(T.riv[1], 1.25, .92, .58, .6)]; T.land = cold ? T.land : deep(T.land, .82, .74, .345, k === 'candy' || k === 'desert' ? 0 : .5); for (const q of ['sand', 'path', 'road', 'pave']) T[q] = deep(T[q], .92, cold ? .97 : .87); }
}

// name, first colour, then w for wall items or r for rugs in the last place
const FURN = {
  bed: ['Bed', '#3d6fe0', 0, ''],
  crib: ['Crib', '#ffd23f', 0, ''],
  sofa: ['Sofa', '#ff5a4e', 0, ''],
  armchair: ['Armchair', '#4cc46a', 0, ''],
  chair: ['Chair', '#ff9f2e', 0, ''],
  table: ['Table', '#a4744a', 0, ''],
  desk: ['Computer desk', '#f3ead9', 0, ''],
  tv: ['TV', '#3b3553', 0, ''],
  shelf: ['Bookshelf', '#c98a5a', 0, ''],
  lamp: ['Lamp', '#ffd23f', 0, ''],
  plant: ['Plant', '#ff9f2e', 0, ''],
  fridge: ['Fridge', '#a9e3d2', 0, ''],
  stove: ['Stove', '#ffffff', 0, ''],
  sink: ['Kitchen sink', '#19b5c9', 0, ''],
  bath: ['Bathtub', '#ffffff', 0, ''],
  toilet: ['Toilet', '#ffffff', 0, ''],
  dresser: ['Dresser', '#ff7fb5', 0, ''],
  piano: ['Piano', '#7f4a2c', 0, ''],
  toybox: ['Toy box', '#ff5a4e', 0, ''],
  teddy: ['Teddy', '#c98a5a', 0, ''],
  fish: ['Fish tank', '#ff9f2e', 0, ''],
  rug: ['Round rug', '#ff9f2e', 0, 'r'],
  window: ['Window', '#ff7fb5', 0, 'w'],
  picture: ['Picture', '#ffd23f', 0, 'w'],
  clock: ['Clock', '#ff5a4e', 0, 'w'],
  board: ['Chalkboard', '#2f7a5c', 0, 'w'],
  garland: ['Party flags', '#ff5a4e', 0, 'w'],
  foodshelf: ['Food shelf', '#4cc46a', 0, ''],
  counter: ['Shop counter', '#19b5c9', 0, ''],
  letters: ['Mail boxes', '#ff5a4e', 0, ''],
  arcadem: ['Arcade game', '#8a5be0', 0, ''],
  rack: ['Clothes rack', '#ff7fb5', 0, ''],
  arch: ['Flower arch', '#ff7fb5', 0, ''],
  slide: ['Slide', '#ff5a4e', 0, ''],
  cake: ['Big cake', '#ff9ec7', 0, ''],
  balloons: ['Balloons', '#ff5a4e', 0, ''],
  bunk: ['Bunk bed', '#19b5c9', 0, ''],
  stool: ['Stool', '#ff5a4e', 0, ''],
  beanbag: ['Beanbag', '#8a5be0', 0, ''],
  counterk: ['Kitchen counter', '#19b5c9', 0, ''],
  shower: ['Shower', '#7fd8e8', 0, ''],
  wardrobe: ['Wardrobe', '#c98a5a', 0, ''],
  dollhouse: ['Dollhouse', '#ffb3c9', 0, ''],
  train: ['Toy train', '#ff5a4e', 0, ''],
  easel: ['Painting easel', '#3d6fe0', 0, ''],
  trampoline: ['Trampoline', '#19b5c9', 0, ''],
  tent: ['Play tent', '#ff9f2e', 0, ''],
  donuts: ['Donut shelf', '#ffb36b', 0, ''],
  oven: ['Pizza oven', '#ff8a6a', 0, ''],
  bigscreen: ['Movie screen', '#ff4f6e', 0, ''],
  washer: ['Washing machine', '#19b5c9', 0, ''],
  petbed: ['Pet bed', '#ff9f2e', 0, ''],
  salonchair: ['Salon chair', '#ff5a9e', 0, ''],
  microphone: ['Microphone', '#ff5a4e', 0, ''],
  drums: ['Drums', '#ff5a4e', 0, ''],
  rugsq: ['Heart rug', '#ff7fb5', 0, 'r'],
  lights: ['Fairy lights', '#ffd23f', 0, 'w'],
  shelfw: ['Wall shelf', '#c98a5a', 0, 'w']
};

// ---------- food and gifts, drawn in a 64 box centred on 0,0 ----------
const FOOD = {
  apple: ['Apple', 5, '<path d="M0-12C-26-26-30 8-14 24-6 30-4 26 0 26S6 30 14 24C30 8 26-26 0-12Z" fill="#ff5a4e"/><path d="M-15-6q-6 8-2 18" stroke="#ffb3a7" stroke-width="5" fill="none" stroke-linecap="round"/><path d="M0-12Q0-22 6-27" stroke="#7f4a2c" stroke-width="4" fill="none"/><path d="M4-18Q20-32 24-18 12-10 4-18Z" fill="#4cc46a"/>'],
  milk: ['Milk', 5, '<path d="M-15-12L-9-28H9L15-12V28H-15Z" fill="#fff" stroke="#b9cbe0" stroke-width="2"/><path d="M-15-2H15V16H-15Z" fill="#3d6fe0"/><circle cy="7" r="6" fill="#fff"/>'],
  pizza: ['Pizza', 12, '<path d="M0 28L-26-16Q0-30 26-16Z" fill="#ffd04a"/><path d="M-28-14Q0-34 28-14L25-8Q0-24-25-8Z" fill="#d98a3a"/><circle cx="-7" cy="-4" r="5" fill="#e0402e"/><circle cx="9" cy="-3" r="5" fill="#e0402e"/><circle cx="1" cy="11" r="4" fill="#e0402e"/>'],
  burger: ['Burger', 12, '<path d="M-26-4Q-24-26 0-26T26-4Z" fill="#e8a04a"/><path d="M-28-4q7 9 14 0 7 9 14 0 7 9 14 0 7 9 14 0V3H-28Z" fill="#6ccf5f"/><rect x="-26" y="3" width="52" height="9" rx="4" fill="#7f4a2c"/><path d="M-26 13H26Q26 24 16 24H-16Q-26 24-26 13Z" fill="#e8a04a"/><path d="M-10-18l4 2M4-20l4 2M12-13l4 1" stroke="#fff3cf" stroke-width="3" stroke-linecap="round"/>'],
  noodles: ['Noodles', 12, '<path d="M-24-4q8-14 16 0 8-14 16 0 8-14 16 0" fill="#ffe08a" stroke="#e8b440" stroke-width="3"/><path d="M-28-2H28Q26 26 0 26T-28-2Z" fill="#ff5a4e"/><path d="M-27 5H27" stroke="#fff" stroke-width="4"/><path d="M6-6L24-30M12-4L30-26" stroke="#7f4a2c" stroke-width="3"/>'],
  taco: ['Taco', 10, '<path d="M-28 16Q-26-20 4-22 28-20 28 16Z" fill="#f0b445"/><path d="M-22-6q4-12 12-10 4-10 14-6 12-4 14 6 8 4 6 12L-16 8Z" fill="#6ccf5f"/><circle cx="-6" cy="-10" r="5" fill="#ff5a4e"/><circle cx="10" cy="-12" r="5" fill="#ff5a4e"/><path d="M-28 16Q-24-10 0-8T28 16Z" fill="#ffd06a"/>'],
  sushi: ['Sushi', 14, '<rect x="-25" y="0" width="50" height="22" rx="10" fill="#fff" stroke="#d5d0e0" stroke-width="2"/><path d="M-28 4Q-24-16 0-16T28 4Q14-4 0-2T-28 4Z" fill="#ff8a5c"/><path d="M-14-11l-4 9M0-14l-3 11M14-12l-3 9" stroke="#ffd0b8" stroke-width="3"/><rect x="-6" y="-15" width="12" height="37" fill="#24443a" opacity=".9"/>'],
  icecream: ['Ice cream', 10, '<path d="M-15 0L0 32 15 0Z" fill="#e8a04a"/><path d="M-9 6L7 20M9 6L-7 20" stroke="#b9732c" stroke-width="2"/><circle cx="-9" cy="-6" r="12" fill="#ff9ec7"/><circle cx="9" cy="-6" r="12" fill="#a9e3d2"/><circle cy="-19" r="12" fill="#fff3d6"/><circle cy="-31" r="4" fill="#ff5a4e"/>'],
  cake: ['Cake', 15, '<path d="M-26-2L20-16 26-2V24H-26Z" fill="#ffd9a0"/><path d="M-26-2L20-16 26-2V4H-26ZM-26 12H26V17H-26Z" fill="#ff7fb5"/><circle cx="8" cy="-18" r="6" fill="#ff5a4e"/>'],
  soup: ['Soup', 10, '<path d="M-28-4H28Q24 24 0 24T-28-4Z" fill="#19b5c9"/><ellipse cy="-4" rx="28" ry="8" fill="#ff9f2e"/><circle cx="-8" cy="-5" r="4" fill="#6ccf5f"/><circle cx="8" cy="-3" r="4" fill="#ffd23f"/><path d="M-6-16q-5-6 0-12M8-16q-5-6 0-12" stroke="#c9c3da" stroke-width="3" fill="none" stroke-linecap="round"/>']
};
const GIFT = {
  bear: ['Teddy', 25, `<g transform="translate(0 28) scale(.68)"><ellipse cy="-24" rx="24" ry="24" fill="#c98a5a"/><ellipse cy="-20" rx="14" ry="15" fill="#e7cab5"/><circle cx="-20" cy="-6" r="10" fill="#b97f59"/><circle cx="20" cy="-6" r="10" fill="#b97f59"/><circle cx="-16" cy="-72" r="9" fill="#b17958"/><circle cx="16" cy="-72" r="9" fill="#b17958"/><circle cy="-58" r="22" fill="#c98a5a"/><ellipse cy="-51" rx="9" ry="7" fill="#e7cab5"/><circle cx="-8" cy="-61" r="3" fill="#2b1b2d"/><circle cx="8" cy="-61" r="3" fill="#2b1b2d"/><circle cy="-54" r="3.500" fill="#2b1b2d"/></g>`],
  ball: ['Ball', 15, '<circle r="25" fill="#ff5a4e"/><path d="M-25 0A25 25 0 0 1 0-25Q-10 0 0 25A25 25 0 0 1-25 0Z" fill="#fff"/><path d="M25 0A25 25 0 0 0 0-25Q16 0 0 25A25 25 0 0 0 25 0Z" fill="#3d6fe0"/><circle r="5" cy="-20" fill="#ffd23f"/>'],
  flowers: ['Flowers', 15, '<path d="M-16 0L-4 30H6L16 0Z" fill="#a9e3d2"/><path d="M-14-6V4M0-12V4M14-6V4" stroke="#3aa95b" stroke-width="4"/><circle cx="-14" cy="-10" r="10" fill="#ff7fb5"/><circle cx="14" cy="-10" r="10" fill="#ffd23f"/><circle cy="-20" r="11" fill="#ff5a4e"/><circle cx="-14" cy="-10" r="3" fill="#fff"/><circle cx="14" cy="-10" r="3" fill="#fff"/><circle cy="-20" r="3" fill="#fff"/>'],
  book: ['Story book', 15, '<rect x="-20" y="-26" width="42" height="52" rx="4" fill="#3d6fe0"/><rect x="-20" y="-26" width="9" height="52" fill="#274ba3"/><path d="M6-16l4 8 9 1-6 7 1 9-8-4-8 4 1-9-6-7 9-1Z" fill="#ffd23f"/><path d="M-10 21H20" stroke="#fff" stroke-width="4"/>'],
  guitar: ['Guitar', 40, '<g transform="rotate(35)"><rect x="-4" y="-38" width="8" height="42" fill="#7f4a2c"/><circle cy="4" r="13" fill="#ff9f2e"/><circle cy="20" r="17" fill="#ff9f2e"/><circle cy="12" r="6" fill="#4a2c1a"/><path d="M0-36V26" stroke="#fff" stroke-width="2"/></g>'],
  kite: ['Kite', 20, '<path d="M6-30L26-6 2 16-14-12Z" fill="#8a5be0"/><path d="M6-30L2 16-14-12Z" fill="#ffd23f"/><path d="M2 16Q-14 18-10 26T-26 30" stroke="#ff5a4e" stroke-width="3" fill="none"/>'],
  robot: ['Robot', 40, '<rect x="-17" y="-26" width="34" height="24" rx="6" fill="#9fd8e6"/><circle cx="-7" cy="-14" r="4" fill="#2b2350"/><circle cx="7" cy="-14" r="4" fill="#2b2350"/><path d="M0-26V-33" stroke="#5d5670" stroke-width="3"/><circle cy="-33" r="3" fill="#ff5a4e"/><rect x="-20" y="1" width="40" height="22" rx="5" fill="#19b5c9"/><circle cy="12" r="6" fill="#ffd23f"/><path d="M-10 23v8M10 23v8M-20 6l-8 8M20 6l8 8" stroke="#5d5670" stroke-width="5" stroke-linecap="round"/>'],
  ring: ['Necklace', 50, '<path d="M-22-22Q-20 18 0 18T22-22" fill="none" stroke="#ffd23f" stroke-width="5"/><path d="M0 30L-11 16-5 8H5L11 16Z" fill="#5fd3ee" stroke="#fff" stroke-width="2"/>']
};
const pic = s => `<svg viewBox="-36 -38 72 72" aria-hidden="true">${s}</svg>`;

const IC = {
  dropin: '<circle cx="8" cy="8" r="3.500"/><path d="M2 20q0-7 6-7 3 0 4.500 2M17 4v9M13.500 9.500L17 13l3.500-3.500M14 19h7"/>',
  island: '<path d="M2 18q3-2 6 0t6 0 6 0 2 0M5 15q7-6 14 0M12 12Q13 7 11 4M11 4Q6 2 4 6M11 4Q16 1 19 5M11 4q-1 0-2 4"/>',
  people: '<circle cx="8" cy="8" r="3.500"/><path d="M2 20q0-7 6-7t6 7"/><circle cx="17" cy="9" r="2.500"/><path d="M16 14q6-1 6 6"/>',
  build: '<path d="M3 11L12 4l9 7M6 9v11h12V9M12 12v6M9 15h6"/>',
  calendar: '<rect x="3" y="5" width="18" height="16" rx="3"/><path d="M3 10h18M8 2v5M16 2v5M8 15h3"/>',
  games: '<rect x="2" y="7" width="20" height="11" rx="5.500"/><path d="M7 10.500v4M5 12.500h4M15.500 11.500h.01M18 14h.01"/>',
  travel: '<path d="M3 15h18l-3 5H6ZM11 13V3l7 8h-7M8 13V7"/>',
  close: '<path d="M6 6l12 12M18 6L6 18"/>', back: '<path d="M15 5l-7 7 7 7"/>', sofa: '<path d="M5 11V8a3 3 0 0 1 3-3h8a3 3 0 0 1 3 3v3M3 12a2 2 0 0 1 4 0v2h10v-2a2 2 0 0 1 4 0v6H3ZM6 18v2M18 18v2"/>',
  edit: '<path d="M4 20l1-5L16 4l4 4L9 19Z"/>', flip: '<path d="M12 3v18M9 7L3 17h6ZM15 7l6 10h-6Z"/>', trash: '<path d="M4 7h16M9 7V4h6v3M6 7l1 14h10l1-14"/>', sound: '<path d="M4 9v6h4l5 4V5L8 9ZM16 9q2 3 0 6M19 6q4 6 0 12"/>', mute: '<path d="M4 9v6h4l5 4V5L8 9ZM17 9l5 6M22 9l-5 6"/>', sun: '<circle cx="12" cy="12" r="4"/><path d="M12 2v3M12 19v3M2 12h3M19 12h3M5 5l2 2M17 17l2 2M19 5l-2 2M7 17l-2 2"/>', user: '<circle cx="12" cy="8" r="4"/><path d="M4 21q0-8 8-8t8 8"/>'
};
const ic = n => `<svg class="ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.200" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${IC[n]}</svg>`;
const heart = (x, y, s, c = '#ff5a4e') => `<path transform="translate(${x} ${y}) scale(${s})" d="M0 9C-16-3-8-14 0-6 8-14 16-3 0 9Z" fill="${c}"/>`;
