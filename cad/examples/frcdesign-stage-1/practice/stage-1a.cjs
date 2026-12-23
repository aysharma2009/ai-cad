const assert = require('node:assert/strict')
const {
  cuboid, tube, planarTube, plate, bolt, pin, boltCircle, holeRow, part, overlap,
  rotateX, rotateZ, translate, union, measureBoundingBox, turn,
} = require('./geometry.cjs')

const hole = 0.196
const rivet = 0.1875
const rows = (length, margin = 0.5) => holeRow([0, 0], [length, 0], margin)
  .map(([distance]) => [distance, hole])

function member(name, a, b, options = {}) {
  return part(name, tube(a, b, options))
}

function chassis(halfSize = 13, crossSpacing = 8) {
  const gap = 4.25
  const railLength = 2 * (halfSize - gap)
  const crossLength = 2 * (halfSize - 1)
  const rails = [-1, 1].flatMap(side => [
    member(`Long rail ${side}`, [-halfSize + gap, side * (halfSize - 0.5), 2],
      [halfSize - gap, side * (halfSize - 0.5), 2], { height: 2, holes: rows(railLength) }),
    member(`End rail ${side}`, [side * (halfSize - 0.5), -halfSize + gap, 2],
      [side * (halfSize - 0.5), halfSize - gap, 2], { height: 2, holes: rows(railLength) }),
  ])
  const cross = [-1, 1].map(side => member(`Cross rail ${side}`,
    [side * crossSpacing / 2, -halfSize + 1, 2], [side * crossSpacing / 2, halfSize - 1, 2],
    { height: 2, holes: rows(crossLength), sideHoles: rows(crossLength) }))
  return { rails, cross, halfSize, crossSpacing, gap }
}

function portal(frame, height = 8) {
  const x = frame.crossSpacing / 2
  const base = 3
  const top = base + height
  const upright = [-1, 1].map(side => part(`Upright ${side}`,
    translate([side * x, 0, 0], planarTube([0, base], [0, top - 1], { holes: rows(height - 1) }))))
  return [...upright, part('Portal top tube',
    planarTube([-x - 0.5, top - 0.5], [x + 0.5, top - 0.5], { holes: rows(2 * x + 1) }))]
}

function triangle({ run = 9, rise = 7, heel = 0 } = {}) {
  const clearance = 0.125
  const lower = [heel + 0.25, 3.5]
  const upper = [heel + run - 0.5 - clearance - 0.5, 3.5 + rise - 1]
  const length = Math.hypot(upper[0] - lower[0], upper[1] - lower[1])
  return [
    part('Triangle base', planarTube([heel - 0.5, 2.5], [heel + run + 0.5, 2.5])),
    part('Triangle upright', planarTube([heel + run, 3], [heel + run, 3.5 + rise])),
    part('Diagonal with square cuts', planarTube(lower, upper, { sideHoles: rows(length, 0.75) })),
  ].map((entry, index) => index === 2 ? { ...entry, solid: translate([0, 0, 0.35], entry.solid) } : entry)
}

function drilledPlate(name, centers, z, thickness = 0.125, radius = 0.25, material = 'aluminum') {
  return part(name, plate(centers.map(([x, y]) => [x, y, 2 * radius]),
    centers.map(([x, y]) => [x, y, hole]), z, thickness), material)
}

function withRivets(name, centers, z, thickness = 0.125) {
  return [
    drilledPlate(name, centers, z, thickness),
    ...centers.map((point, i) => part(`${name} rivet ${i + 1}`,
      bolt(point, z - 0.16, thickness + 0.16, rivet, 0.36), 'hardware')),
  ]
}

function sideWork(frame, height = 8, thickness = 0.125, hardware = false) {
  const x = frame.crossSpacing / 2
  const top = 3 + height - 0.5
  const gusset = hardware ? withRivets : (name, points, z) => [drilledPlate(name, points, z)]
  const groups = [
    ...gusset('Upper left gusset', [[-x, top - 1], [-x, top - 1.5], [-x, top], [-x + 0.5, top]], 0.5),
    ...gusset('Upper right gusset', [[x, top - 1], [x, top - 1.5], [x, top], [x - 0.5, top]], 0.5),
    ...gusset('Lower gusset practice', [[-x, 4], [-x, 3.5], [-x, 2]], 0.5),
  ]
  const sideHoles = [-1, 1].flatMap(side => [[side * x, 4.5], [side * x, 5], [side * x, 7.5], [side * x, 8]])
  const panel = drilledPlate('Polycarbonate side plate', sideHoles, -0.5 - thickness, thickness, 0.4, 'polycarbonate')
  if (hardware) {
    sideHoles.forEach((point, index) => groups.push(part(`Side plate rivet ${index + 1}`,
      pin(point, rivet, -0.5 - thickness - 0.08, thickness + 0.16), 'hardware')))
  }
  return [...groups, panel].map(entry => ({ ...entry, solid: rotateX(Math.PI / 2, entry.solid) }))
}

function mount(center, base) {
  const mounts = boltCircle(center, 2, 4, turn / 8)
  const anchors = [[center[0] - 0.5, base, hole], [center[0] + 0.5, base, hole]]
  return part('Motor plate', plate([[...center, 2.5], ...anchors.map(([x, y]) => [x, y, 0.52])],
    [...anchors, ...mounts, [...center, 1.25]], 0.5, 0.25))
}

function driveCorners(frame, { rivets = false, modules = false, screws = false } = {}) {
  const radial = frame.halfSize - 0.5
  const inner = frame.halfSize - frame.gap
  const pattern = [[inner - 0.5, radial], [inner - 1, radial], [radial, inner - 0.5], [radial, inner - 1]]
  const modulePattern = Array.from({ length: 3 }, (_, i) => inner - 1.5 - 0.5 * i)
    .flatMap(point => [[point, radial], [radial, point]])
  const wheelAxis = frame.halfSize - 3.15
  // Surrogate geometry preserves orientation and a shared interface pattern.
  const envelope = plate([[wheelAxis, wheelAxis, 3.25], ...modulePattern.map(([x, y]) => [x, y, 0.55])],
    modulePattern.map(([x, y]) => [x, y, hole]), 0.75, 0.25)
  const wheel = translate([wheelAxis, wheelAxis, 1.75], rotateX(Math.PI / 2, pin([0, 0], 3.5, -0.6, 1.2)))
  const motors = [[wheelAxis - 1.3, wheelAxis], [wheelAxis, wheelAxis - 1.3]]
    .map(point => pin(point, 1.3, 1, 1.5))
  const gusset = rivets ? withRivets('Corner gusset', pattern, 3) : [drilledPlate('Corner gusset', pattern, 3)]
  const seed = [...gusset]
  if (modules) seed.push(
    part('MK4i surrogate mounting body', envelope, 'module'),
    part('MK4i surrogate wheel', wheel, 'rubber'),
    ...motors.map((solid, i) => part(`MK4i surrogate motor ${i + 1}`, solid, 'module')),
  )
  if (screws) seed.push(...modulePattern.map((point, i) =>
    part(`Module mounting screw ${i + 1}`, bolt(point, 0.96, 2.5), 'hardware')))
  return Array.from({ length: 4 }, (_, index) => seed.map(entry => ({
    ...entry, name: `Corner ${index + 1} ${entry.name}`, solid: rotateZ(turn * index / 4, entry.solid),
  }))).flat()
}

function opposedGussets(frame) {
  const radial = frame.halfSize - 0.5
  const inner = frame.halfSize - frame.gap
  const centers = [[inner - 0.5, radial], [inner - 1, radial], [radial, inner - 0.5], [radial, inner - 1]]
  const upper = withRivets('Top gusset', centers, 3)
  const lower = withRivets('Bottom gusset', centers.map(([x, y]) => [x, -y]), -1)
    .map(entry => ({ ...entry, solid: rotateX(Math.PI, entry.solid) }))
  return [...upper, ...lower]
}

function middleGussets(frame, hardware = false) {
  const x = frame.crossSpacing / 2
  const y = frame.halfSize - 1
  const centers = [[x, y - 0.5], [x, y - 1], [x - 0.25, y + 0.5], [x - 0.75, y + 0.5]]
  const seed = hardware ? withRivets('Cross-rail gusset', centers, 3) : [drilledPlate('Cross-rail gusset', centers, 3)]
  if (!hardware) return seed
  return [0, Math.PI].flatMap(angle => seed.map(entry => ({
    ...entry, name: `${entry.name} ${angle ? 'opposite' : 'seed'}`, solid: rotateZ(angle, entry.solid),
  })))
}

function practiceA(add, check) {
  const frame = chassis()
  const full = [...frame.rails, ...frame.cross]
  const sample = (length) => [
    member('1 × 1 open tube', [0, 0, 0], [length, 0, 0]),
    member('2 × 1 open tube', [0, 2, 0], [length + 1, 2, 0], { height: 2 }),
  ]
  add('1a-s1-e0-navigation', [...full, ...driveCorners(frame, { modules: true }), ...middleGussets(frame)])
  add('1a-s1-e1-first-tubes', sample(4))
  add('1a-s1-e1-depth-edit', sample(6))
  add('1a-s1-e2-cross-rails', full)
  const blocks = Array.from({ length: 4 }, (_, i) => cuboid({ center: [0, i, 0], size: [2, 1, 1] }))
  add('1a-s1-e3-fused-trial', [part('One joined body', union(...blocks))])
  const separate = blocks.map((_, i) => member(`Tube ${i + 1}`, [-1, i, 0], [1, i, 0]))
  add('1a-s1-e3-separate-tubes', separate)
  add('1a-s1-e3-1-symmetry', [-1, 1].map(sign => member(`Mirrored stock ${sign}`, [-2, 2 * sign, 0], [2, 2 * sign, 0])))
  add('1a-s1-e3-2-rail-layout', frame.cross)
  add('1a-s1-e4-drive-frame', full)
  add('1a-s1-e5-box-frame', [...full, ...portal(frame)])
  add('1a-s1-e5-box-frame-edited', [...chassis(15, 10).rails, ...chassis(15, 10).cross, ...portal(chassis(15, 10), 9)])
  const triangular = triangle()
  const changedTriangle = triangle({ rise: 9 })
  add('1a-s1-e6-triangle', triangular)
  add('1a-s1-e6-triangle-edited', changedTriangle)

  const bearingCenters = [[0, 0], [2, 0], [1.1, 1.4]]
  const bearingPlate = points => part('Bearing plate', plate(points.map(p => [...p, 1.625]),
    points.map(p => [...p, 1.125]), 0, 0.25))
  add('1a-s2-e1-two-bearings', [bearingPlate(bearingCenters.slice(0, 2))])
  add('1a-s2-e1-two-bearings-rebuilt', [bearingPlate([[0, 0], [2, 0.75]])])
  add('1a-s2-e1-three-bearings', [bearingPlate(bearingCenters)])
  const corners = driveCorners(frame)
  add('1a-s2-e2-gussets', [...full, corners[0], ...middleGussets(frame)])
  add('1a-s2-e3-superstructure-plates', [...full, ...portal(frame), ...sideWork(frame)])
  add('1a-s2-e4-motor-plate', [
    member('Drilled tube', [-2, 0, 0], [2, 0, 0], { holes: [[1.5, hole], [2.5, hole]] }),
    mount([0, 1.875], 0),
  ])
  const sideMount = mount([0, 8.625], 10.5)
  add('1a-s2-e4-superstructure-mount', [...full, ...portal(frame), ...sideWork(frame),
    { ...sideMount, solid: rotateX(Math.PI / 2, sideMount.solid) }])

  const opposed = opposedGussets(frame)
  add('1a-s3-e1-rivets', [...full, ...opposed])
  add('1a-s3-e2-swerve', [...full, ...driveCorners(frame, { rivets: true, modules: true })])
  add('1a-s3-e3-cross-rail-gusset', [...full, ...middleGussets(frame)])
  const assembled = [...full, ...driveCorners(frame, { rivets: true, modules: true, screws: true }), ...middleGussets(frame, true)]
  add('1a-s3-e4-complete-drive', assembled)
  add('1a-s3-e5-complete-frame', [...assembled, ...portal(frame), ...sideWork(frame, 8, 0.125, true)])

  check('Tube depth edit', () => assert.equal(measureBoundingBox(sample(6)[0].solid)[1][0], 6))
  check('Four separate symmetric tube bodies remain 2 in long', () => {
    assert.equal(separate.length, 4)
    for (const entry of separate) {
      const [low, high] = measureBoundingBox(entry.solid)
      assert.equal(high[0] - low[0], 2)
      assert.equal(low[0], -1)
    }
  })
  check('Cross rails are 8 in apart, stop at the rail faces and do not intersect', () => {
    const midpoint = entry => measureBoundingBox(entry.solid).reduce((sum, point) => sum + point[0], 0) / 2
    assert.equal(midpoint(frame.cross[1]) - midpoint(frame.cross[0]), 8)
    full.forEach((a, i) => full.slice(i + 1).forEach(b => assert.ok(overlap(a, b) < 1e-5, `${a.name} / ${b.name}`)))
  })
  check('Portal follows cross rail spacing and height edits', () => {
    assert.equal(measureBoundingBox(portal(frame)[2].solid)[1][0], 4.5)
    assert.equal(measureBoundingBox(portal(chassis(15, 10), 9)[2].solid)[1][0], 5.5)
    assert.equal(measureBoundingBox(portal(chassis(15, 10), 9)[2].solid)[1][2], 12)
  })
  check('Triangle rise edit regenerates the diagonal and keeps separate stock', () => {
    assert.equal(measureBoundingBox(changedTriangle[1].solid)[1][2] - measureBoundingBox(triangular[1].solid)[1][2], 2)
    assert.ok(measureBoundingBox(changedTriangle[2].solid)[1][2] > measureBoundingBox(triangular[2].solid)[1][2])
    for (const set of [triangular, changedTriangle]) {
      set.forEach((a, i) => set.slice(i + 1).forEach(b => assert.ok(overlap(a, b) < 1e-5, `${a.name} / ${b.name}`)))
    }
  })
  check('Four rotated module placements and six screws per corner', () => {
    assert.equal(assembled.filter(entry => entry.name.includes('surrogate wheel')).length, 4)
    assert.equal(assembled.filter(entry => entry.name.includes('mounting screw')).length, 24)
  })
  check('Opposed rivet heads face away from the top and bottom of the rails', () => {
    const upperRivet = measureBoundingBox(opposed[1].solid)
    const lowerRivet = measureBoundingBox(opposed[6].solid)
    assert.ok(upperRivet[1][2] > 3.125 && upperRivet[0][2] < 3)
    assert.ok(lowerRivet[0][2] < 0.875 && lowerRivet[1][2] > 1)
  })
}

module.exports = { practiceA }
