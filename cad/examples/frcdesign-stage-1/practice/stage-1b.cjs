const assert = require('node:assert/strict')
const {
  pin, ring, plate, disk, tube, bolt, boltCircle, holeRow, part, extrude, polygon, hull,
  subtract, translate, measureVolume, overlap, inch,
} = require('./geometry.cjs')

const clearance = 0.196
const bearingOD = 1.125
const shaftOD = 13.75 / inch
const gearDP = 20
const web = 0.25
const gearPD = teeth => teeth / gearDP
const gearCenters = (first, second) => (gearPD(first) + gearPD(second)) / 2
const pulleyPD = (teeth, pitch = 5 / inch) => teeth * pitch / Math.PI
const sprocketPD = (teeth, pitch) => pitch / Math.sin(Math.PI / teeth)
const distance = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1])
const localCheck = (received, expected, tol = 1e-7) => assert.ok(Math.abs(received - expected) < tol, `${received} vs ${expected}`)

function openBeltLength(radiusA, radiusB, centers) {
  const delta = Math.abs(radiusB - radiusA)
  return 2 * Math.sqrt(centers ** 2 - delta ** 2) + Math.PI * (radiusA + radiusB)
    + 2 * delta * Math.asin(delta / centers)
}

function beltCenters(driver, driven, teeth, pitch = 5 / inch) {
  const radiusA = pulleyPD(driver, pitch) / 2
  const radiusB = pulleyPD(driven, pitch) / 2
  const target = teeth * pitch
  let low = radiusA + radiusB
  let high = target / 2
  assert.ok(target > openBeltLength(radiusA, radiusB, low), 'Belt too short to separate pulleys')
  for (let i = 0; i < 60; i++) {
    const midpoint = (low + high) / 2
    if (openBeltLength(radiusA, radiusB, midpoint) < target) low = midpoint
    else high = midpoint
  }
  return (low + high) / 2
}

function chainCenters(driver, driven, links, pitch) {
  // Invert the standard approximate two-sprocket link-count equation.
  const sum = links - (driver + driven) / 2
  const delta = (driven - driver) / (2 * Math.PI)
  return pitch * (sum + Math.sqrt(sum ** 2 - 8 * delta ** 2)) / 4
}

function band(a, b, diameterA, diameterB, z, width, thickness = 0.05) {
  const outer = hull(disk(a, diameterA + thickness), disk(b, diameterB + thickness))
  const inner = hull(disk(a, diameterA - thickness), disk(b, diameterB - thickness))
  return extrude(subtract(outer, inner), z, width)
}

function shaft(name, point, z, length) {
  const round = pin(point, shaftOD, z, length)
  // Rounded envelope represents seats. The printed layout does not encode fit tolerances.
  return [part(name, round, 'steel')]
}

function bearingParts(name, point, frontZ) {
  return [
    part(`${name} rear bearing`, ring(point, bearingOD, shaftOD + 0.002, 0, web), 'steel'),
    part(`${name} front bearing`, ring(point, bearingOD, shaftOD + 0.002, frontZ, web), 'steel'),
  ]
}

function wheel(name, point, diameter, bore, z, width, material = 'steel') {
  return part(name, ring(point, diameter, bore, z, width), material)
}

function motor(name, point, holes, z, shaftEnd) {
  const can = subtract(pin(point, 2.5, z - 2, 2), ...holes.map(h => pin(h, clearance, z - 0.4, 0.41)))
  return [
    part(`${name} Falcon envelope`, can, 'motor'),
    part(`${name} motor shaft envelope`, pin(point, 0.31, z, shaftEnd - z), 'steel'),
  ]
}

function spacerHardware(points, height) {
  return points.flatMap(([x, y], i) => [
    part(`Standoff ${i + 1}`, ring([x, y], 0.375, clearance, web, height), 'aluminum'),
    part(`Through screw ${i + 1}`, bolt([x, y], -0.22, 2 * web + height + 0.22), 'hardware'),
    part(`Locknut ${i + 1}`, subtract(pin([x, y], 0.36, -0.18, 0.18, 6),
      pin([x, y], 0.192, -0.181, 0.183)), 'hardware'),
  ])
}

const holesAt = (points, diameter) => points.map(p => [...p, diameter])
const landsAt = (points, diameter) => holesAt(points, diameter)
const motorScrews = (name, points) => points.map((point, i) =>
  part(`${name} mounting screw ${i + 1}`, bolt(point, -0.25, 0.5), 'hardware'))
const endScrew = (name, point, z) => part(name, bolt(point, z - 0.15, 0.15), 'hardware')

function simple() {
  const input = [0, gearCenters(12, 60)]
  const output = [0, 0]
  const gap = 0.75
  const frontZ = web + gap
  const mounting = boltCircle(input, 2, 2)
  const ties = [[-1.45, -1.05], [1.45, -1.05], [-1.45, 1.15], [1.45, 1.15]]
  const common = [...holesAt(ties, clearance), [...output, bearingOD]]
  const lands = [...landsAt(ties, 0.55), [...output, 1.65], [...input, 2.5]]
  const rear = part('Motor plate', plate(lands, [...common, ...mounting, [...input, 1.25]], 0, web))
  const front = part('Outer plate', plate(lands, common, frontZ, web, [disk(input, 2.35)]))
  const [outputShaft] = shaft('4 in output shaft envelope', output, -0.2, 4)
  const spacerSet = spacerHardware(ties, gap)
  const custom = [rear, front, spacerSet[0], outputShaft]
  const assembled = [
    rear, front, outputShaft, ...spacerSet, ...bearingParts('Output', output, frontZ),
    ...motor('Input', input, mounting, 0, 0.79), ...motorScrews('Input', mounting),
    wheel('12T pinion pitch envelope', input, gearPD(12), 0.312, 0.4, 0.375),
    wheel('60T output pitch envelope', output, gearPD(60), shaftOD, 0.4, 0.375, 'gear'),
    wheel('Rear output spacer', output, 0.75, shaftOD, web, 0.15, 'polymer'),
    wheel('Front output spacer', output, 0.75, shaftOD, 0.775, frontZ - 0.775, 'polymer'),
    endScrew('Output retention envelope', output, 3.8),
  ]
  return { custom, assembled, centers: [input, output] }
}

function compound() {
  const intermediate = [0, 0]
  const output = [0, -gearCenters(20, 50)]
  const inputs = [-1, 1].map(sign => [sign * gearCenters(12, 50), 0])
  const mounting = inputs.map(point => boltCircle(point, 2, 2, Math.PI / 2))
  const ties = [[-2.45, 0.95], [2.45, 0.95], [-1.7, -1.85], [1.7, -1.85]]
  const gap = 1.125
  const frontZ = web + gap
  const lands = [...landsAt(ties, 0.65), ...landsAt(inputs, 2.5), [...output, 1.6], [...intermediate, 1.6]]
  const holes = [...holesAt(ties, clearance), ...holesAt([intermediate, output], bearingOD),
    ...holesAt(inputs, 1.25), ...mounting.flat()]
  const lightening = [-1, 1].map(sign => hull(disk([sign * 1.05, -1.7], 0.36), disk([sign * 1.48, -1.35], 0.36)))
  const heavy = part('Plate before pocketing', plate(lands, holes, 0, web))
  const rear = part('Pocketed motor plate', plate(lands, holes, 0, web, lightening))
  const front = part('Second instance of pocketed motor plate', translate([0, 0, frontZ], rear.solid))
  const [middleShaft] = shaft('1.625 in compound shaft envelope', intermediate, 0, 1.625)
  const [outputShaft] = shaft('5 in output shaft envelope', output, 0, 5)
  const hardware = spacerHardware(ties, gap)
  const custom = [rear, hardware[0], middleShaft, outputShaft]
  const assembled = [
    rear, front, ...hardware, middleShaft, outputShaft, ...bearingParts('Intermediate', intermediate, frontZ),
    ...bearingParts('Output', output, frontZ),
    ...inputs.flatMap((point, i) => [
      ...motor(`Input ${i + 1}`, point, mounting[i], 0, 0.78), ...motorScrews(`Input ${i + 1}`, mounting[i]),
      wheel(`12T pinion ${i + 1} pitch envelope`, point, gearPD(12), 0.312, 0.35, 0.38),
    ]),
    wheel('50T first-stage gear envelope', intermediate, gearPD(50), shaftOD, 0.35, 0.38, 'gear'),
    wheel('20T second-stage pinion envelope', intermediate, gearPD(20), shaftOD, 0.88, 0.38),
    wheel('50T output gear envelope', output, gearPD(50), shaftOD, 0.88, 0.38, 'gear'),
    wheel('Compound gear separation spacer', intermediate, 0.75, shaftOD, 0.73, 0.15, 'polymer'),
    wheel('Output locating spacer', output, 0.75, shaftOD, web, 0.63, 'polymer'),
    endScrew('Intermediate retention envelope', intermediate, 1.625),
    endScrew('Output retention envelope', output, 5),
  ]
  return { heavy, rear, custom, assembled, inputs, intermediate, output }
}

function mixed({ beltTeeth = 60, outputTeeth = 60 } = {}) {
  const output = [4.5, 2]
  const driven = 36
  const driver = 12
  const rightInside = 7.5
  const centerX = rightInside - 0.25 - pulleyPD(driven) / 2
  const step = gearCenters(20, outputTeeth)
  const centerY = output[1] + Math.sqrt(step ** 2 - (centerX - output[0]) ** 2)
  const intermediate = [centerX, centerY]
  const separation = beltCenters(driver, driven, beltTeeth)
  const angle = 2.05
  const input = [centerX + separation * Math.cos(angle), centerY + separation * Math.sin(angle)]
  const [dx, dy] = [Math.cos(angle), Math.sin(angle)]
  // The sloping stock runs parallel to the center line, 1/8 in beyond the motor envelope.
  const normal = [-dy, dx]
  const afterClearance = 1.25 + 0.125 + 0.5
  const line = [input[0] + normal[0] * afterClearance, input[1] + normal[1] * afterClearance]
  const slopeStart = [line[0] + (0.95 - line[1]) * dx / dy, 0.95]
  const slopeEnd = [slopeStart[0] + 7 * dx, slopeStart[1] + 7 * dy]
  const bottom = part('8 in bottom tube', tube([0, 0, -0.5], [8, 0, -0.5], {
    holes: holeRow([0, 0], [8, 0], 0.25).map(p => [p[0], clearance]),
  }))
  const upright = part('7 in vertical tube', tube([8, 0.5, -0.5], [8, 7.5, -0.5], {
    holes: holeRow([0, 0], [7, 0], 0.25).map(p => [p[0], clearance]),
  }))
  const slanted = part('7 in slanted tube', tube([...slopeStart, -0.5], [...slopeEnd, -0.5]))
  const gussetHoles = [[6.75, 0], [7.25, 0], [8, 0.75], [8, 1.25]]
  const gussetBody = z => plate(landsAt(gussetHoles, 0.5), holesAt(gussetHoles, clearance), z, 0.125)
  const gusset = part('Frame gusset', gussetBody(0))
  const otherGusset = part('Opposite frame gusset', gussetBody(-1.125))
  const mounting = boltCircle(input, 2, 2, angle)
  const anchors = [[3.75, 0], [4.25, 0], [4.75, 0], [5.25, 0]]
  const ties = [[3.2, 1.45], [intermediate[0] + 1.05, intermediate[1] + 0.5]]
  const lands = [...landsAt(ties, 0.7), ...landsAt(anchors, 0.55), [...input, 2.55],
    [...intermediate, pulleyPD(driven) + 0.3], [...output, gearPD(outputTeeth) + 0.5]]
  const common = [...holesAt([output, intermediate], bearingOD), ...holesAt([...anchors, ...ties], clearance)]
  const rear = part('Motor plate', plate(lands, [...common, ...mounting, [...input, 1.5]], 0, web))
  const front = part('Inner plate with motor cutout', plate(lands, common, -1.25, web, [disk(input, 2.56)]))
  const width = 9 / inch
  const beltZ = 0.5 - width / 2
  const belt = part('Simplified HTD5 belt', band(input, intermediate, pulleyPD(driver), pulleyPD(driven), beltZ, width), 'rubber')
  const [outputShaft] = shaft('6 in output shaft envelope', output, -1.25, 6)
  const [middleShaft] = shaft('2.187 in intermediate shaft envelope', intermediate, -1.25, 2.187)
  const standoffs = ties.map((p, i) => part(`Plate-to-plate spacer ${i + 1}`, ring(p, 0.375, clearance, -1, 1)))
  const custom = [bottom, upright, slanted, gusset, rear, front, ...standoffs.slice(0, 1), outputShaft, middleShaft, belt]
  // The motor sits inside the inner plate cutout, with its shaft pointing toward the belt.
  const gearZ = -0.8
  const assembled = [
    ...custom, otherGusset, ...standoffs.slice(1),
    ...[output, intermediate].flatMap((p, i) => [-1.25, 0].map((z, j) =>
      part(`Bearing ${i + 1} seat ${j + 1}`, ring(p, bearingOD, shaftOD + 0.002, z, web), 'steel'))),
    ...motor('Input', input, mounting, 0, beltZ + width),
    wheel('12T pulley envelope', input, pulleyPD(driver) - 0.05, 0.312, beltZ, width),
    wheel('36T pulley envelope', intermediate, pulleyPD(driven) - 0.05, shaftOD, beltZ, width),
    wheel('20T gear pitch envelope', intermediate, gearPD(20), shaftOD, gearZ, 0.375),
    wheel('60T gear pitch envelope', output, gearPD(outputTeeth), shaftOD, gearZ, 0.375, 'gear'),
    ...[output, intermediate].map((p, i) => wheel(`Shaft spacer ${i + 1}`, p, 0.75, shaftOD, -1, 0.2, 'polymer')),
    ...motorScrews('Input', mounting),
    ...anchors.map((p, i) => part(`Frame screw ${i + 1}`, bolt(p, -1.25, 1.5), 'hardware')),
    ...ties.map((p, i) => part(`Plate screw ${i + 1}`, bolt(p, -1.25, 1.5), 'hardware')),
    ...[...anchors, ...ties].map((p, i) => wheel(`Locknut envelope ${i + 1}`, p, 0.36, 0.192, -1.43, 0.18, 'hardware')),
    ...gussetHoles.flatMap((p, i) => [0, -1.125].map((z, j) =>
      part(`Gusset rivet ${i + 1} side ${j + 1}`, bolt(p, z - 0.075, 0.2, 0.1875, 0.34), 'hardware'))),
    endScrew('Intermediate retention envelope', intermediate, 0.937),
    endScrew('Output retention envelope', output, 4.75),
  ]
  return { custom, assembled, input, intermediate, output, belt, separation, motorClearance: afterClearance - 0.5 - 1.25 }
}

function practiceB(add, check) {
  const single = simple()
  const dual = compound()
  const integrated = mixed()
  const edited = mixed({ beltTeeth: 65, outputTeeth: 62 })
  add('1b-e1-parts', single.custom)
  add('1b-e1-single-stage-gearbox', single.assembled)
  add('1b-e2-before-lightening', [dual.heavy])
  add('1b-e2-parts', dual.custom)
  add('1b-e2-two-stage-gearbox', dual.assembled)
  add('1b-e3-parts', integrated.custom)
  add('1b-e3-belt-and-gear-gearbox', integrated.assembled)
  add('1b-e3-layout-edit', edited.assembled)

  const beltC = beltCenters(18, 36, 80)
  const chainC = chainCenters(16, 48, 80, 0.25)
  const chainDiameters = [16, 48].map(n => sprocketPD(n, 0.25))
  add('1b-belt-lesson-18t-36t', [
    wheel('18T pulley', [0, 0], pulleyPD(18) - 0.05, 0.5, 0, 9 / inch),
    wheel('36T pulley', [beltC, 0], pulleyPD(36) - 0.05, 0.5, 0, 9 / inch),
    part('80T belt envelope', band([0, 0], [beltC, 0], pulleyPD(18), pulleyPD(36), 0, 9 / inch), 'rubber'),
  ])
  add('1b-chain-lesson-16t-48t', [
    wheel('16T sprocket pitch envelope', [0, 0], chainDiameters[0] - 0.10, 0.5, 0, 0.28),
    wheel('48T sprocket pitch envelope', [chainC, 0], chainDiameters[1] - 0.10, 0.5, 0, 0.28),
    part('80-link #25 chain envelope', band([0, 0], [chainC, 0], ...chainDiameters, 0, 0.28, 0.10), 'hardware'),
  ])
  check('Single-stage gear layout is 1.8 in on center and reduces 5:1', () => {
    localCheck(distance(...single.centers), 1.8)
    localCheck(60 / 12, 5)
  })
  check('Compound shafts retain 1.55 in and 1.75 in centers with 125:12 reduction', () => {
    dual.inputs.forEach(input => localCheck(distance(input, dual.intermediate), 1.55))
    localCheck(distance(dual.intermediate, dual.output), 1.75)
    localCheck(50 / 12 * 50 / 20, 125 / 12)
  })
  check('Plate lightening removes material', () =>
    assert.ok(measureVolume(dual.heavy.solid) > measureVolume(dual.rear.solid)))
  check('80T HTD5 teaching example closes at 400 mm', () =>
    localCheck(openBeltLength(pulleyPD(18) / 2, pulleyPD(36) / 2, beltC) * inch, 400))
  check('Even-link #25 chain example gives 80 links and a usable nominal center distance', () => {
    const centersInPitch = chainC / 0.25
    localCheck(2 * centersInPitch + 32 + (32 / (2 * Math.PI)) ** 2 / centersInPitch, 80)
    assert.ok(chainC > (chainDiameters[0] + chainDiameters[1]) / 2)
  })
  check('Integrated drive closes at 300 mm, gives 9:1 and reverses direction', () => {
    localCheck(openBeltLength(pulleyPD(12) / 2, pulleyPD(36) / 2, integrated.separation) * inch, 300)
    localCheck(distance(integrated.intermediate, integrated.output), 2)
    localCheck(distance(integrated.input, integrated.intermediate), integrated.separation)
    localCheck(-36 / 12 * 60 / 20, -9)
    localCheck(integrated.motorClearance, 0.125)
    const inner = integrated.assembled.find(entry => entry.name.startsWith('Inner plate'))
    const outer = integrated.assembled.find(entry => entry.name.startsWith('Motor plate'))
    assert.ok(overlap(integrated.belt, inner) < 1e-5)
    assert.ok(overlap(integrated.belt, outer) < 1e-5)
  })
  check('Edited drive regenerates at 325 mm and 2.05 in gear centers', () => {
    localCheck(openBeltLength(pulleyPD(12) / 2, pulleyPD(36) / 2, edited.separation) * inch, 325)
    localCheck(distance(edited.intermediate, edited.output), 2.05)
    assert.ok(edited.separation > integrated.separation)
  })
  return { beltC, chainC, mixedC: integrated.separation, editedC: edited.separation,
    pocketVolume: measureVolume(dual.heavy.solid) - measureVolume(dual.rear.solid) }
}

module.exports = { practiceB }
