import fs from 'node:fs';
import path from 'node:path';
import { createRequire } from 'node:module';
import { pathToFileURL } from 'node:url';

const SKILL_ROOT = "C:\\Users\\sumat\\Documents\\youtube_bot\\stickman_director\\skills\\directing-stickman-videos";
const TELUGU_FONT_PATH = "C:\\Users\\sumat\\Documents\\youtube_bot\\stickman_output\\short_20261212_145115\\fonts\\NirmalaB.ttf";
const require = createRequire(path.join(SKILL_ROOT, 'package.json'));
const { GlobalFonts } = require('@napi-rs/canvas');
const kitUrl = pathToFileURL(path.join(SKILL_ROOT, 'scripts', 'b-code-motion-kit.mjs')).href;
const {
  clamp, lerp, seg, EASE, withParallax, drawPuppet,
  drawSteamWisps, drawRainStreaks, drawComicImpact, drawSpeedLines,
  registerBundledFonts, renderCodeAnimation,
} = await import(kitUrl);

const plan = JSON.parse(fs.readFileSync("C:\\Users\\sumat\\Documents\\youtube_bot\\stickman_output\\short_20261212_145115\\scene_plan.json", 'utf8'));
const wordsData = JSON.parse(fs.readFileSync("C:\\Users\\sumat\\Documents\\youtube_bot\\stickman_output\\short_20261212_145115\\words.json", 'utf8'));
const words = wordsData.words || [];

registerBundledFonts(SKILL_ROOT);
if (TELUGU_FONT_PATH && fs.existsSync(TELUGU_FONT_PATH)) {
  GlobalFonts.registerFromPath(TELUGU_FONT_PATH, 'TeluguBold');
}

const PALETTES = {
  warm_paper:    { bg: '#FBF7EE', floor: '#E8DFCC', wall: '#F4ECDC', accent: '#E63946', ink: '#1C1B1A', dark: false },
  midnight_blue: { bg: '#131B2E', floor: '#1D2944', wall: '#18223A', accent: '#EF4444', ink: '#141414', dark: true },
  cafe_cream:    { bg: '#F7EFE2', floor: '#DFCBB2', wall: '#EFE2CE', accent: '#D96B27', ink: '#1E1A17', dark: false },
  chaos_red:     { bg: '#FFF0EE', floor: '#F3D2CE', wall: '#FBE0DC', accent: '#D62828', ink: '#181414', dark: false },
  studio_white:  { bg: '#FDFDFC', floor: '#ECECE8', wall: '#F7F7F4', accent: '#2563EB', ink: '#191916', dark: false },
};

function isSpeakingAt(t) {
  for (const w of words) {
    if (t >= w.start && t <= w.end) return true;
  }
  return false;
}

function sceneAt(t) {
  for (const s of plan.scenes) {
    if (t >= s.start && t < s.end) return s;
  }
  return plan.scenes[plan.scenes.length - 1];
}

function drawBackground(ctx, W, H, scene, pal, t) {
  ctx.fillStyle = pal.bg;
  ctx.fillRect(0, 0, W, H);

  // Subtle architectural / grid lines
  ctx.save();
  ctx.strokeStyle = pal.dark ? 'rgba(255,255,255,0.06)' : 'rgba(30,28,26,0.05)';
  ctx.lineWidth = 2;
  for (let x = 60; x < W; x += 90) {
    ctx.beginPath(); ctx.moveTo(x, 0); ctx.lineTo(x, 1280); ctx.stroke();
  }
  for (let y = 60; y < 1280; y += 90) {
    ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(W, y); ctx.stroke();
  }
  ctx.restore();

  // Floor plane (keeps bottom clean for Shorts captions)
  const floorY = 1230;
  ctx.fillStyle = pal.floor;
  ctx.fillRect(0, floorY, W, H - floorY);
  ctx.strokeStyle = pal.dark ? '#F5F1E8' : pal.ink;
  ctx.lineWidth = 6;
  ctx.beginPath(); ctx.moveTo(0, floorY); ctx.lineTo(W, floorY); ctx.stroke();

  // Setting details
  const lineCol = pal.dark ? '#E8EDF7' : pal.ink;
  ctx.save();
  ctx.strokeStyle = lineCol;
  ctx.lineWidth = 5;
  ctx.lineCap = 'round';
  ctx.lineJoin = 'round';

  if (scene.setting === 'bedroom') {
    // Window + moon/stars + bed silhouette
    ctx.fillStyle = pal.dark ? '#0D1321' : '#CFE2F3';
    ctx.fillRect(110, 340, 240, 260);
    ctx.strokeRect(110, 340, 240, 260);
    ctx.beginPath(); ctx.moveTo(230, 340); ctx.lineTo(230, 600); ctx.moveTo(110, 470); ctx.lineTo(350, 470); ctx.stroke();
    ctx.fillStyle = '#FFD166';
    ctx.beginPath(); ctx.arc(285, 405, 28, 0, Math.PI * 2); ctx.fill();
    // Bed at left back
    ctx.fillStyle = pal.dark ? '#2E3C5E' : '#DCE4EE';
    ctx.fillRect(70, floorY - 120, 290, 120);
    ctx.strokeRect(70, floorY - 120, 290, 120);
    ctx.fillStyle = '#FFFFFF';
    ctx.fillRect(90, floorY - 155, 110, 38);
    ctx.strokeRect(90, floorY - 155, 110, 38);
  } else if (scene.setting === 'office') {
    // Desk & wall clock
    ctx.fillStyle = pal.dark ? '#2B3347' : '#D8C3A5';
    ctx.fillRect(670, floorY - 165, 310, 24);
    ctx.strokeRect(670, floorY - 165, 310, 24);
    ctx.beginPath(); ctx.moveTo(705, floorY - 141); ctx.lineTo(705, floorY); ctx.moveTo(945, floorY - 141); ctx.lineTo(945, floorY); ctx.stroke();
    // Wall clock
    ctx.fillStyle = '#FFFFFF';
    ctx.beginPath(); ctx.arc(820, 420, 65, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(820, 420); ctx.lineTo(820, 378); ctx.moveTo(820, 420); ctx.lineTo(855, 435); ctx.stroke();
  } else if (scene.setting === 'cafe') {
    // Cafe chalkboard + round table
    ctx.fillStyle = '#2B3A2E';
    ctx.fillRect(100, 350, 280, 180);
    ctx.strokeRect(100, 350, 280, 180);
    ctx.fillStyle = '#F5EFE6';
    ctx.font = '700 32px Caveat';
    ctx.fillText('COFFEE $9', 155, 450);
    ctx.fillStyle = '#C99B6B';
    ctx.fillRect(700, floorY - 160, 230, 20);
    ctx.strokeRect(700, floorY - 160, 230, 20);
    ctx.beginPath(); ctx.moveTo(815, floorY - 140); ctx.lineTo(815, floorY); ctx.moveTo(755, floorY); ctx.lineTo(875, floorY); ctx.stroke();
  } else if (scene.setting === 'street') {
    // Streetlamp + distant buildings
    ctx.fillStyle = pal.dark ? '#1F2A44' : '#DCE2EC';
    ctx.fillRect(70, 560, 160, floorY - 560);
    ctx.strokeRect(70, 560, 160, floorY - 560);
    ctx.beginPath(); ctx.moveTo(880, floorY); ctx.lineTo(880, 410); ctx.lineTo(790, 410); ctx.stroke();
    ctx.fillStyle = '#FFE066';
    ctx.beginPath(); ctx.arc(790, 430, 24, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
  } else if (scene.setting === 'living_room') {
    // Sofa & wall frame
    ctx.fillStyle = pal.dark ? '#384664' : '#E5989B';
    ctx.fillRect(110, floorY - 145, 360, 145);
    ctx.strokeRect(110, floorY - 145, 360, 145);
    ctx.fillStyle = '#FFF8EC';
    ctx.fillRect(150, 380, 180, 140);
    ctx.strokeRect(150, 380, 180, 140);
  }
  ctx.restore();
}

function drawProp(ctx, prop, px, py, pal, t) {
  if (!prop || prop === 'none') return;
  ctx.save();
  ctx.translate(px, py);
  ctx.strokeStyle = '#181716';
  ctx.lineWidth = 4.5;
  ctx.lineJoin = 'round';
  ctx.lineCap = 'round';

  if (prop === 'phone') {
    ctx.fillStyle = '#22262E';
    ctx.beginPath(); ctx.roundRect(-24, -44, 48, 88, 9); ctx.fill(); ctx.stroke();
    ctx.fillStyle = '#60A5FA';
    ctx.fillRect(-17, -33, 34, 62);
  } else if (prop === 'laptop') {
    ctx.fillStyle = '#D1D5DB';
    ctx.fillRect(-62, -46, 124, 72); ctx.strokeRect(-62, -46, 124, 72);
    ctx.fillStyle = '#3B82F6';
    ctx.fillRect(-52, -38, 104, 56);
    ctx.fillStyle = '#9CA3AF';
    ctx.fillRect(-74, 26, 148, 14); ctx.strokeRect(-74, 26, 148, 14);
  } else if (prop === 'coffee') {
    ctx.fillStyle = '#FFFFFF';
    ctx.fillRect(-26, -34, 52, 58); ctx.strokeRect(-26, -34, 52, 58);
    ctx.beginPath(); ctx.arc(28, -5, 14, -Math.PI / 2, Math.PI / 2); ctx.stroke();
    drawSteamWisps(ctx, 0, -45, t, 3, pal.dark ? 'rgba(255,255,255,0.65)' : 'rgba(90,90,90,0.45)');
  } else if (prop === 'alarm') {
    ctx.fillStyle = '#EF4444';
    ctx.beginPath(); ctx.arc(0, 0, 38, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
    ctx.fillStyle = '#FFFFFF';
    ctx.beginPath(); ctx.arc(0, 0, 28, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(0, -18); ctx.moveTo(0, 0); ctx.lineTo(14, 6); ctx.stroke();
  } else if (prop === 'money') {
    ctx.fillStyle = '#4ADE80';
    ctx.fillRect(-46, -24, 92, 48); ctx.strokeRect(-46, -24, 92, 48);
    ctx.fillStyle = '#14532D';
    ctx.font = '700 32px ArchivoBlack';
    ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    ctx.fillText('$$$', 0, 2);
  } else if (prop === 'idea_bulb') {
    const glow = 0.7 + 0.3 * Math.sin(t * 7);
    ctx.fillStyle = `rgba(255, 224, 66, ${glow})`;
    ctx.beginPath(); ctx.arc(0, -10, 34, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
    ctx.fillStyle = '#9CA3AF';
    ctx.fillRect(-14, 22, 28, 16); ctx.strokeRect(-14, 22, 28, 16);
  } else if (prop === 'clipboard') {
    ctx.fillStyle = '#D97706';
    ctx.fillRect(-38, -50, 76, 100); ctx.strokeRect(-38, -50, 76, 100);
    ctx.fillStyle = '#FFFFFF';
    ctx.fillRect(-30, -38, 60, 78);
    ctx.beginPath(); ctx.moveTo(-18, -16); ctx.lineTo(18, -16); ctx.moveTo(-18, 4); ctx.lineTo(18, 4); ctx.moveTo(-18, 24); ctx.lineTo(10, 24); ctx.stroke();
  } else if (prop === 'trophy') {
    ctx.fillStyle = '#FBBF24';
    ctx.beginPath(); ctx.moveTo(-34, -42); ctx.lineTo(34, -42); ctx.lineTo(22, 8); ctx.lineTo(-22, 8); ctx.closePath(); ctx.fill(); ctx.stroke();
    ctx.fillRect(-10, 8, 20, 26); ctx.strokeRect(-10, 8, 20, 26);
    ctx.fillRect(-26, 34, 52, 14); ctx.strokeRect(-26, 34, 52, 14);
  }
  ctx.restore();
}

function getPoseRig(pose, t, localT, px, footY, scale = 1.65) {
  const shY = footY - 168 * scale;
  const hipY = footY - 92 * scale;
  let walkPhase = null;
  let headTilt = Math.sin(t * 2.5) * 0.04;
  let facing = 1;
  let leftHand = { x: px - 58 * scale, y: shY + 62 * scale, bend: 1 };
  let rightHand = { x: px + 62 * scale, y: shY + 58 * scale, bend: -1 };

  if (pose === 'walk') {
    walkPhase = t * 8.5;
    leftHand = { x: px - 35 * scale + Math.sin(walkPhase) * 35 * scale, y: shY + 55 * scale, bend: 1 };
    rightHand = { x: px + 35 * scale - Math.sin(walkPhase) * 35 * scale, y: shY + 55 * scale, bend: -1 };
  } else if (pose === 'panic') {
    headTilt = Math.sin(t * 18) * 0.14;
    leftHand = { x: px - 88 * scale, y: shY - 52 * scale + Math.sin(t * 20) * 14, bend: 1 };
    rightHand = { x: px + 88 * scale, y: shY - 52 * scale + Math.cos(t * 20) * 14, bend: -1 };
  } else if (pose === 'facepalm') {
    headTilt = 0.16;
    rightHand = { x: px + 42 * scale, y: footY - 238 * scale, bend: -1 };
    leftHand = { x: px - 52 * scale, y: hipY + 15 * scale, bend: 1 };
  } else if (pose === 'point') {
    rightHand = { x: px + 95 * scale, y: shY - 12 * scale + Math.sin(t * 6) * 8, bend: -1 };
    leftHand = { x: px - 45 * scale, y: hipY - 5 * scale, bend: 1 };
  } else if (pose === 'celebrate') {
    headTilt = Math.sin(t * 8) * 0.1;
    leftHand = { x: px - 72 * scale, y: shY - 78 * scale + Math.sin(t * 10) * 16, bend: 1 };
    rightHand = { x: px + 72 * scale, y: shY - 78 * scale + Math.cos(t * 10) * 16, bend: -1 };
  } else if (pose === 'slump') {
    headTilt = 0.32;
    leftHand = { x: px - 36 * scale, y: hipY + 34 * scale, bend: 1 };
    rightHand = { x: px + 36 * scale, y: hipY + 34 * scale, bend: -1 };
  } else if (pose === 'sneak') {
    walkPhase = t * 4.5;
    headTilt = 0.15;
    leftHand = { x: px + 26 * scale, y: shY + 28 * scale, bend: 1 };
    rightHand = { x: px + 52 * scale, y: shY + 20 * scale, bend: -1 };
  } else if (pose === 'phone') {
    headTilt = 0.14;
    rightHand = { x: px + 46 * scale, y: shY + 8 * scale, bend: -1 };
    leftHand = { x: px - 44 * scale, y: hipY + 12 * scale, bend: 1 };
  } else if (pose === 'type') {
    leftHand = { x: px + 45 * scale, y: shY + 24 * scale + Math.sin(t * 28) * 10, bend: 1 };
    rightHand = { x: px + 68 * scale, y: shY + 24 * scale + Math.cos(t * 28) * 10, bend: -1 };
  } else {
    // Expressive stand with conversational gesture bounce
    rightHand = { x: px + 66 * scale, y: shY + 22 * scale + Math.sin(t * 5) * 18, bend: -1 };
  }
  return { walkPhase, headTilt, facing, leftHand, rightHand };
}

function drawFX(ctx, fx, cx, cy, t, localT, W, H, pal) {
  if (!fx || fx === 'none') return;
  if (fx === 'impact') {
    drawComicImpact(ctx, cx, cy - 180, clamp(localT / 0.65), 170, pal.accent);
  } else if (fx === 'speed_lines') {
    drawSpeedLines(ctx, W, H, t, 0.42, pal.dark ? 'rgba(255,255,255,0.28)' : 'rgba(20,20,20,0.16)');
  } else if (fx === 'steam') {
    drawSteamWisps(ctx, cx, cy - 420, t, 4, pal.accent);
  } else if (fx === 'rain') {
    drawRainStreaks(ctx, 0, 220, W, 1020, t, 48);
  } else if (fx === 'sweat') {
    ctx.save();
    ctx.fillStyle = '#38BDF8';
    ctx.strokeStyle = '#0C4A6E';
    ctx.lineWidth = 3;
    const dropY = (t * 95) % 45;
    ctx.beginPath();
    ctx.arc(cx + 85, cy - 350 + dropY, 11, 0, Math.PI * 2);
    ctx.fill(); ctx.stroke();
    ctx.restore();
  } else if (fx === 'question_marks') {
    ctx.save();
    ctx.fillStyle = pal.accent;
    ctx.font = '700 68px ArchivoBlack';
    ctx.fillText('?', cx - 105, cy - 440 + Math.sin(t * 6) * 10);
    ctx.fillText('?!', cx + 80, cy - 465 + Math.cos(t * 6) * 10);
    ctx.restore();
  } else if (fx === 'hearts') {
    ctx.save();
    ctx.fillStyle = '#EF4444';
    ctx.font = '700 54px NotoSans';
    ctx.fillText('♥', cx - 80, cy - 440 - ((t * 40) % 40));
    ctx.fillText('♥', cx + 70, cy - 470 - ((t * 55) % 45));
    ctx.restore();
  }
}

function drawExpressiveFace(ctx, hx, hy, headR, headTilt, facing, blink, mouthState, expression) {
  ctx.save();
  ctx.translate(hx, hy);
  ctx.rotate(headTilt);

  // Crisp head outline so white head stands out on both light and dark backgrounds
  ctx.fillStyle = '#FDFBF7';
  ctx.strokeStyle = '#181716';
  ctx.lineWidth = 7;
  ctx.beginPath();
  ctx.arc(0, 0, headR, 0, Math.PI * 2);
  ctx.fill();
  ctx.stroke();

  const ex = facing * 12;
  ctx.fillStyle = '#181716';
  ctx.strokeStyle = '#181716';
  ctx.lineCap = 'round';

  // Eyes
  if (blink) {
    ctx.lineWidth = 5;
    ctx.beginPath();
    ctx.moveTo(ex - 24, -6); ctx.lineTo(ex - 8, -6);
    ctx.moveTo(ex + 8, -6); ctx.lineTo(ex + 24, -6);
    ctx.stroke();
  } else {
    ctx.beginPath();
    ctx.ellipse(ex - 16, -8, 6.5, 10.5, 0, 0, Math.PI * 2);
    ctx.ellipse(ex + 16, -8, 6.5, 10.5, 0, 0, Math.PI * 2);
    ctx.fill();
  }

  // Expressive eyebrows
  ctx.lineWidth = 5;
  if (expression === 'panic' || expression === 'surprised') {
    ctx.beginPath();
    ctx.arc(ex - 16, -24, 11, Math.PI + 0.3, -0.3);
    ctx.stroke();
    ctx.beginPath();
    ctx.arc(ex + 16, -24, 11, Math.PI + 0.3, -0.3);
    ctx.stroke();
  } else if (expression === 'frown') {
    ctx.beginPath();
    ctx.moveTo(ex - 26, -24); ctx.lineTo(ex - 6, -18);
    ctx.moveTo(ex + 26, -24); ctx.lineTo(ex + 6, -18);
    ctx.stroke();
  } else if (expression === 'smug') {
    ctx.beginPath();
    ctx.moveTo(ex - 26, -22); ctx.lineTo(ex - 6, -22);
    ctx.moveTo(ex + 6, -26); ctx.lineTo(ex + 26, -20);
    ctx.stroke();
  }

  // Mouth
  ctx.lineWidth = 5.5;
  if (mouthState === 'talk') {
    ctx.beginPath();
    ctx.ellipse(ex, 22, 13, 16, 0, 0, Math.PI * 2);
    ctx.fill();
  } else if (mouthState === 'surprised') {
    ctx.beginPath();
    ctx.ellipse(ex, 22, 11, 14, 0, 0, Math.PI * 2);
    ctx.stroke();
  } else if (mouthState === 'smile') {
    ctx.beginPath();
    ctx.arc(ex, 14, 18, 0.25, Math.PI - 0.25);
    ctx.stroke();
  } else if (mouthState === 'frown') {
    ctx.beginPath();
    ctx.arc(ex, 34, 16, Math.PI + 0.35, -0.35);
    ctx.stroke();
  } else {
    ctx.beginPath();
    ctx.moveTo(ex - 14, 22); ctx.lineTo(ex + 14, 22);
    ctx.stroke();
  }
  ctx.restore();
}

const audioSpec = {
  voicePath: "C:\\Users\\sumat\\Documents\\youtube_bot\\stickman_output\\short_20261212_145115\\voiceover.mp3",
  bgm: plan.bgm,
  bgmGain: 0.11,
  cues: plan.scenes
    .filter(s => s.sfx && s.sfx !== 'none')
    .map(s => ({ time: s.start + 0.05, sfx: s.sfx, gain: 0.28 })),
};

await renderCodeAnimation({
  width: 1080,
  height: 1920,
  fps: 30,
  duration: plan.duration,
  audioSpec,
  outputMp4Path: "C:\\Users\\sumat\\Documents\\youtube_bot\\stickman_output\\short_20261212_145115\\raw_stickman.mp4",
  drawFrame: async (ctx, t, f, W, H) => {
    const scene = sceneAt(t);
    const pal = PALETTES[scene.palette] || PALETTES.warm_paper;
    const localT = Math.max(0, t - scene.start);
    const speaking = isSpeakingAt(t);
    const blink = (t % 3.2) > 3.07;

    let cam = { zoom: 1, panX: 0, panY: 0, shakeX: 0, shakeY: 0 };
    if (scene.camera === 'push_in') {
      cam.zoom = lerp(1.0, 1.13, seg(localT, 0, Math.max(0.8, scene.end - scene.start), 'outCubic'));
      cam.panY = -45;
    } else if (scene.camera === 'shake') {
      const decay = Math.max(0, 1 - localT / 0.8);
      cam.shakeX = Math.sin(t * 48) * 16 * decay;
      cam.shakeY = Math.cos(t * 43) * 12 * decay;
      cam.zoom = 1.07;
    } else if (scene.camera === 'wide') {
      cam.zoom = 0.94;
    } else if (scene.camera === 'tilt_dramatic') {
      cam.zoom = 1.15;
      cam.panX = 25;
      cam.panY = -70;
    }

    withParallax(ctx, W, H, cam, 1.0, () => {
      drawBackground(ctx, W, H, scene, pal, t);

      const scale = 1.78;
      const mainX = scene.second_character ? 375 : 535;
      const footY = 1230;
      const rig = getPoseRig(scene.pose, t, localT, mainX, footY, scale);
      const mouthState = speaking && (Math.floor(t * 14) % 2 === 0)
        ? 'talk'
        : (scene.expression === 'panic' ? 'surprised' : scene.expression === 'smug' ? 'smile' : scene.expression);

      const limbCol = pal.dark ? '#F8FAFC' : '#181716';
      const headR = 72;
      const headOffsetY = -222 * scale;
      drawPuppet(ctx, {
        x: mainX,
        footY,
        headCircleRadius: 0,
        headOffsetY,
        shoulderY: -168 * scale,
        shoulderSpread: 6,
        hipSpread: 8,
        legUpper: 46 * scale,
        legLower: 46 * scale,
        armUpper: 48 * scale,
        armLower: 46 * scale,
        limbColor: limbCol,
        limbWidth: 11,
        handStyle: 'round',
        handRadius: 15,
        headTilt: rig.headTilt,
        facing: rig.facing,
        walkPhase: rig.walkPhase,
        leftHand: rig.leftHand,
        rightHand: rig.rightHand,
        bodyDrawer: (c, bx, baseHipY, shY) => {
          c.save();
          c.strokeStyle = limbCol;
          c.lineWidth = 11;
          c.lineCap = 'round';
          c.beginPath(); c.moveTo(bx, baseHipY); c.lineTo(bx, shY - 24); c.stroke();
          c.restore();
        },
      });
      const bob = rig.walkPhase !== null ? Math.abs(Math.sin(rig.walkPhase)) * 5 : 0;
      drawExpressiveFace(ctx, mainX, footY + headOffsetY - bob, headR, rig.headTilt, rig.facing, blink, mouthState, scene.expression);

      // Prop placement near hand/desk or floating above head for idea_bulb
      if (scene.prop && scene.prop !== 'none') {
        const propX = scene.prop === 'idea_bulb'
          ? mainX + 105
          : scene.prop === 'laptop'
            ? mainX + 190
            : rig.rightHand.x + 38;
        const propY = scene.prop === 'idea_bulb'
          ? footY + headOffsetY - 125
          : scene.prop === 'laptop'
            ? footY - 195
            : rig.rightHand.y - 12;
        drawProp(ctx, scene.prop, propX, propY, pal, t);
      }

      // Optional second stickman character on right
      if (scene.second_character) {
        const rx = 770;
        const s2 = scale * 0.94;
        const rHeadOffset = -222 * s2;
        const rRig = getPoseRig('stand', t + 1.1, localT, rx, footY, s2);
        const rCol = pal.accent;
        drawPuppet(ctx, {
          x: rx,
          footY,
          headCircleRadius: 0,
          headOffsetY: rHeadOffset,
          shoulderY: -168 * s2,
          shoulderSpread: 6,
          hipSpread: 8,
          legUpper: 46 * s2,
          legLower: 46 * s2,
          armUpper: 48 * s2,
          armLower: 46 * s2,
          limbColor: rCol,
          limbWidth: 10,
          handStyle: 'round',
          handRadius: 14,
          headTilt: -rRig.headTilt,
          facing: -1,
          leftHand: { x: rx - 105, y: footY - 150 * s2 + Math.sin(t * 5) * 14, bend: 1 },
          rightHand: { x: rx + 75, y: footY - 105 * s2, bend: -1 },
          bodyDrawer: (c, bx, baseHipY, shY) => {
            c.save();
            c.strokeStyle = rCol;
            c.lineWidth = 10;
            c.lineCap = 'round';
            c.beginPath(); c.moveTo(bx, baseHipY); c.lineTo(bx, shY - 22); c.stroke();
            c.restore();
          },
        });
        drawExpressiveFace(
          ctx,
          rx,
          footY + rHeadOffset,
          68,
          -rRig.headTilt,
          -1,
          (t + 1.4) % 3.4 > 3.25,
          speaking ? 'surprised' : 'calm',
          'surprised'
        );
      }

      drawFX(ctx, scene.fx, mainX, footY, t, localT, W, H, pal);
    });

    // Top hook / comic banner (stays in Shorts safe top margin y=145..260)
    const bannerText = t < 3.0 ? plan.hook_headline : (scene.banner || '');
    if (bannerText) {
      ctx.save();
      ctx.font = '700 44px TeluguBold, ArchivoBlack';
      const tw = ctx.measureText(bannerText).width;
      const bw = Math.min(920, tw + 74);
      const bx = (W - bw) / 2;
      const by = 155;
      ctx.fillStyle = pal.accent;
      ctx.strokeStyle = '#111111';
      ctx.lineWidth = 6;
      ctx.beginPath(); ctx.roundRect(bx, by, bw, 86, 20); ctx.fill(); ctx.stroke();
      ctx.fillStyle = '#FFFFFF';
      ctx.textAlign = 'center';
      ctx.textBaseline = 'middle';
      ctx.fillText(bannerText, W / 2, by + 44, bw - 36);
      ctx.restore();
    }
  },
});
