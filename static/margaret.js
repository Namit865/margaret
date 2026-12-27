// Margaret's room: draws it, opens and closes the door, and moves her body, face and lips.
// index.html uses it. The drawings themselves are in room.svg. Blinking, breathing and rubbing her hip are CSS animations in room.css.

const MOOD_TIME = 800;   // milliseconds for her to change from one mood to the next
const LIP_TIME = 45;     // milliseconds for her lips to go about two thirds of the way to a new shape
const NUMBER = /-?\d+(\.\d+)?/g;   // finds every number in a piece of text, such as "M -14,2.5"

// Her mouth is four numbers:
//   width: half the distance between the corners     open: the gap between her lips
//   round: 0 is a flat mouth, 1 is a circle          tuck: how far the lower lip lifts to her teeth
const MOUTHS = {
  sil: { width: 23, open: 0, round: 0, tuck: 0 },
  PP: { width: 21, open: 0, round: 0, tuck: 1 },
  FF: { width: 21, open: 4, round: 0, tuck: 3 },
  TH: { width: 21, open: 6, round: 0.1, tuck: 0 },
  DD: { width: 21, open: 6, round: 0, tuck: 0 },
  kk: { width: 20, open: 8, round: 0.1, tuck: 0 },
  CH: { width: 16, open: 7, round: 0.5, tuck: 0 },
  SS: { width: 22, open: 4, round: 0, tuck: 0 },
  nn: { width: 21, open: 5, round: 0, tuck: 0 },
  RR: { width: 17, open: 6, round: 0.4, tuck: 0 },
  aa: { width: 20, open: 16, round: 0.3, tuck: 0 },
  E: { width: 25, open: 11, round: 0.1, tuck: 0 },
  ih: { width: 25, open: 7, round: 0, tuck: 0 },
  oh: { width: 13, open: 13, round: 0.9, tuck: 0 },
  ou: { width: 9, open: 8, round: 1, tuck: 0 },
};
// How far the corners of her mouth lift in each mood. Below 0 they turn down.
const CORNERS = { settled: 6, unsure: 1, upset: -4 };

// The door swings into the room. At 107 degrees we look exactly along its edge, so it is gone from view.
const CLOSED = { transform: "rotateY(0deg)", opacity: 1 };
const OPEN = { transform: "rotateY(107deg)", opacity: 0 };

let room, door;                                     // the two things drawRoom() puts on the page
let movingParts = [];                               // every shape that looks different in another mood
let mix = { settled: 0, unsure: 1, upset: 0 };      // how much of each mood she shows now. Adds up to 1.
let oldMix = mix, newMix = mix, moodStarted = 0;    // where the change of mood began, where it ends, and when it began
let mouth = { ...MOUTHS.sil };                      // her mouth now
let mouthTarget = MOUTHS.sil;                       // the shape it is moving towards
let doorIsOpen = false;
let lastFrame = 0;                                  // when we last drew a frame

const prefersStillness = () => matchMedia("(prefers-reduced-motion: reduce)").matches;


// ---------- Setting up ----------

export async function drawRoom(container) {
  const stage = document.createElement("div");
  stage.className = "room-stage";
  const answer = await fetch("/static/room.svg");
  stage.innerHTML = await answer.text();
  room = stage.querySelector("svg");

  // The door is drawn in the same file. Move it into its own box, so that it can swing.
  door = document.createElement("div");
  door.className = "door-leaf";
  door.append(room.querySelector("#door-picture"));
  stage.append(door);
  room.setAttribute("aria-hidden", "true");   // nobody can see her until the door opens

  if (getComputedStyle(container).position === "static") container.style.position = "relative";
  container.prepend(stage);

  movingParts = findMovingParts();
  drawMood();
  drawMouth();
  if (lastFrame === 0) requestAnimationFrame(everyFrame);   // start the loop, but only once
}

// The drawings also know three reasons ("hip", "shy" or "washed") that change what she does with her hands. Our page
// doesn't use them yet. To use one, call this once, after drawRoom() and before her door opens.
export function setReason(reason) {
  room.dataset.reason = reason;   // this writes data-reason="hip" on the picture, where room.css can see it
  movingParts = findMovingParts(reason);
  drawMood();
}

// Remember the numbers of each shape in all three moods, so we don't have to read them again on every frame.
function findMovingParts(reason) {
  const everyShape = [...room.querySelectorAll("*")];
  const shapes = everyShape.filter((shape) => Object.keys(shape.dataset).length > 0);   // dataset holds the data- attributes of a shape
  return shapes.map((shape) => {
    const attribute = shape.tagName === "path" ? "d" : "transform";   // a path has its shape in d, a group its place in transform
    // drawMood() changes the shape, so the first time we keep the drawing from the file. ??= means: only if there is nothing yet.
    shape.dataset.settled ??= shape.getAttribute(attribute);

    // Take the first drawing the shape has: for this reason in this mood, for every reason in this mood, or settled.
    // || means: if there is nothing on the left, use what is on the right. So a reason we don't know changes nothing.
    const drawingFor = (mood) =>
      shape.getAttribute(`data-${reason}-${mood}`) || shape.getAttribute(`data-${mood}`) || shape.dataset.settled;
    const numbersFor = (mood) => drawingFor(mood).match(NUMBER).map(Number);

    return {
      shape, attribute, text: shape.dataset.settled,
      settled: numbersFor("settled"), unsure: numbersFor("unsure"), upset: numbersFor("upset"),
    };
  });
}


// ---------- The loop: the browser runs this before it paints each frame ----------

function everyFrame(now) {
  const passed = now - lastFrame;
  lastFrame = now;
  const moodMoved = moveMood(now);
  const mouthMoved = moveMouth(passed);
  if (moodMoved) drawMood();
  if (moodMoved || mouthMoved) drawMouth();   // her mood changes the corners of her mouth too
  requestAnimationFrame(everyFrame);
}


// ---------- Her mood ----------

export function setMood(mood) {
  if (!(mood in CORNERS)) return;   // not one of her three moods
  if (newMix[mood] === 1) return;   // she is already in this mood, or on her way to it
  oldMix = mix;
  newMix = { settled: 0, unsure: 0, upset: 0, [mood]: 1 };   // [mood] uses the word inside the variable as the name
  moodStarted = performance.now();
}

function moveMood(now) {
  if (mix === newMix) return false;
  let part = Math.min(1, Math.max(0, (now - moodStarted) / MOOD_TIME));   // 0 at the start, 1 at the end
  if (part === 1 || prefersStillness()) {
    mix = newMix;
    return true;
  }
  part = part * part * (3 - 2 * part);   // start slowly and stop slowly, like a real movement
  mix = {
    settled: between(oldMix.settled, newMix.settled, part),
    unsure: between(oldMix.unsure, newMix.unsure, part),
    upset: between(oldMix.upset, newMix.upset, part),
  };
  return true;
}

// Every number in the drawing becomes a mixture of its three moods.
function drawMood() {
  room.dataset.mood = Object.keys(newMix).find((mood) => newMix[mood] === 1);   // the mood she is going to, for room.css
  for (const { shape, attribute, text, settled, unsure, upset } of movingParts) {
    let i = 0;
    const mixed = text.replace(NUMBER, () => {
      const number = settled[i] * mix.settled + unsure[i] * mix.unsure + upset[i] * mix.upset;
      i += 1;
      return number.toFixed(2);
    });
    shape.setAttribute(attribute, mixed);
  }
}

// A number part of the way from one number to another: 0 gives from, 1 gives to, 0.5 gives the middle.
function between(from, to, part) {
  return from + (to - from) * part;
}


// ---------- Her mouth ----------

export function setMouth(shape) {
  mouthTarget = MOUTHS[shape] || MOUTHS.sil;
}

// Go part of the way to the target on each frame. Far away it moves fast, close by it moves slowly, as lips do.
function moveMouth(passed) {
  const furthest = Math.max(...Object.keys(mouth).map((name) => Math.abs(mouthTarget[name] - mouth[name])));
  if (furthest === 0) return false;
  const part = furthest < 0.02 ? 1 : 1 - Math.exp(-passed / LIP_TIME);   // the same speed on slow and fast screens
  for (const name in mouth) mouth[name] = between(mouth[name], mouthTarget[name], part);
  return true;
}

// Work out the curves of her lips from the four numbers. 0,0 is the middle of her mouth, and minus y is up.
function drawMouth() {
  const { width, open, round, tuck } = mouth;
  const lift = CORNERS.settled * mix.settled + CORNERS.unsure * mix.unsure + CORNERS.upset * mix.upset;
  const bend = width * (0.45 + round * 0.45);               // a long bend makes round lips, a short one pointed corners
  const top = lift * 0.35 - open * (0.3 + round * 0.35);    // the lower edge of the upper lip
  const bottom = lift * 0.35 + open * 0.95 - tuck;          // the upper edge of the lower lip
  const corner = between(-lift, (top + bottom) / 2, round); // the corners smile, but in round lips they sit halfway up
  const upperLip = 4 + round * 0.5 - tuck * 0.6;            // how thick each lip is
  const lowerLip = 5 + round * 1.5 - tuck * 0.6;

  // C draws a curve: two points that pull the line, then the point where it ends.
  const start = `M ${-width},${corner}`;
  const upperEdge = `C ${-bend},${top} ${bend},${top} ${width},${corner}`;
  const lowerEdgeBack = `C ${bend},${bottom} ${-bend},${bottom} ${-width},${corner}`;
  const gap = `${start} ${upperEdge} ${lowerEdgeBack} Z`;

  const upperOutline = `C ${-bend},${top - upperLip * 0.7} -9,${top - upperLip} -4,${top - upperLip}
    L 0,${top - upperLip + 1.6} L 4,${top - upperLip} C 9,${top - upperLip} ${bend},${top - upperLip * 0.7} ${width},${corner}`;
  const lowerOutline = `C ${bend},${bottom + lowerLip * 1.3} ${-bend},${bottom + lowerLip * 1.3} ${-width},${corner}`;

  const teeth = Math.min(5, open * 0.6) * (1 - round * 0.5);   // she shows a little of her upper teeth, never the whole row
  const teethEdge = `C ${bend},${top + teeth} ${-bend},${top + teeth} ${-width},${corner}`;

  const tongue = Math.min(7, open * 0.4);  // and a little of her tongue, lying at the bottom
  const tongueEdge = `C ${-bend},${bottom - tongue} ${bend},${bottom - tongue} ${width},${corner}`;

  draw("margaret-mouth-inside", gap);
  draw("margaret-teeth", `${start} ${upperEdge} ${teethEdge} Z`);
  draw("margaret-tongue", `M ${width},${corner} ${lowerEdgeBack} ${tongueEdge} Z`);
  draw("margaret-lips", `${start} ${upperOutline} ${lowerOutline} Z ${gap}`);   // the lips, with the gap cut out
}

function draw(id, line) {
  room.querySelector("#" + id).setAttribute("d", line);
}


// ---------- Her door ----------

export async function knockOnDoor() {
  // Flattening the ring towards its top looks like lifting it off the door. It drops back twice.
  const down = { transform: "scaleY(1)" };
  const up = { transform: "scaleY(0.72)" };
  const ring = door.querySelector("#door-knocker-ring");
  ring.animate([down, up, down, down, up, down], 700);
  await wait(700);
}

export async function openDoor() {
  doorIsOpen = true;
  room.removeAttribute("aria-hidden");   // now screen readers can find her as well
  await swingDoor(CLOSED, OPEN, 1100);
  if (doorIsOpen) door.style.visibility = "hidden";   // someone may have closed it again while it was opening
}

export async function closeDoor() {
  if (!doorIsOpen) return;
  doorIsOpen = false;
  room.setAttribute("aria-hidden", "true");
  door.style.visibility = "visible";
  await swingDoor(OPEN, CLOSED, 800);
}

// Someone who has asked their computer for less movement gets a fade instead of a swing.
async function swingDoor(from, to, duration) {
  const property = prefersStillness() ? "opacity" : "transform";
  const frames = { [property]: [from[property], to[property]] };
  // "ease-in-out" starts and stops gently. "forwards" means: stay as you are at the end.
  door.animate(frames, { duration, easing: "ease-in-out", fill: "forwards" });
  await wait(duration);
}

// We wait with a timer, because an animation never reports its end while the page is in a hidden tab.
function wait(milliseconds) {
  return new Promise((resolve) => setTimeout(resolve, milliseconds));
}
