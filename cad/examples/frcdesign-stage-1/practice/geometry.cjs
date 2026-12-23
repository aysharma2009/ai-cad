const {
  primitives, booleans, hulls, extrusions, transforms, measurements, geometries,
} = require(process.env.FRC_JSCAD_PACKAGE || '@jscad/modeling')
const { cuboid, cylinder, circle, polygon } = primitives
const { subtract, intersect, union } = booleans
const { hull } = hulls
const { extrudeLinear } = extrusions
const { rotateX, rotateY, rotateZ, translate } = transforms
const { measureVolume, measureBoundingBox } = measurements
const { geom3 } = geometries
const inch = 25.4
const turn = 2 * Math.PI
const eps = 0.001

function disk([x, y], diameter) {
  return circle({ center: [x, y], radius: diameter / 2, segments: 40 })
}

function extrude(profile, z, thickness) {
  return translate([0, 0, z], extrudeLinear({ height: thickness }, profile))
}

function plate(lands, holes, z, thickness, pockets = []) {
  const outline = hull(...lands.map(([x, y, diameter]) => disk([x, y], diameter)))
  const cuts = [...holes.map(([x, y, diameter]) => disk([x, y], diameter)), ...pockets]
  return extrude(cuts.length ? subtract(outline, ...cuts) : outline, z, thickness)
}

function pin([x, y], diameter, z, height, segments = 32) {
  return cylinder({ center: [x, y, z + height / 2], radius: diameter / 2, height, segments })
}

function ring(point, outer, inner, z, height) {
  return subtract(pin(point, outer, z, height), pin(point, inner, z - eps, height + 2 * eps))
}

function bolt(point, z, grip, diameter = 0.19, headDiameter = 0.31) {
  return union(pin(point, diameter, z, grip + eps), pin(point, headDiameter, z + grip, 0.11))
}

function holeRow(start, end, margin = 0.5, pitch = 0.5) {
  const length = Math.hypot(end[0] - start[0], end[1] - start[1])
  return Array.from({ length: Math.max(0, 1 + Math.floor((length - 2 * margin + eps) / pitch)) }, (_, i) => {
    const fraction = (margin + i * pitch) / length
    return start.map((value, axis) => value + fraction * (end[axis] - value))
  })
}

function tube(start, end, { width = 1, height = 1, wall = 1 / 16, holes = [], sideHoles = [] } = {}) {
  const length = Math.hypot(end[0] - start[0], end[1] - start[1])
  const angle = Math.atan2(end[1] - start[1], end[0] - start[0])
  const outer = cuboid({ center: [length / 2, 0, 0], size: [length, width, height] })
  const inner = cuboid({ center: [length / 2, 0, 0], size: [length + 2 * eps, width - 2 * wall, height - 2 * wall] })
  const drills = holes.map(([offset, diameter]) => pin([offset, 0], diameter, -height, 2 * height, 16))
  const sideDrills = sideHoles.map(([offset, diameter]) => rotateX(Math.PI / 2, pin([offset, 0], diameter, -width, 2 * width, 16)))
  return translate(start, rotateZ(angle, subtract(outer, inner, ...drills, ...sideDrills)))
}

function planarTube(start, end, options) {
  return rotateX(Math.PI / 2, tube([...start, 0], [...end, 0], options))
}

function boltCircle([x, y], pitchDiameter, count, phase = 0, diameter = 0.196) {
  return Array.from({ length: count }, (_, index) => {
    const angle = phase + turn * index / count
    return [x + pitchDiameter / 2 * Math.cos(angle), y + pitchDiameter / 2 * Math.sin(angle), diameter]
  })
}

function part(name, solid, material = 'aluminum') {
  return { name, solid, material }
}

function overlap(a, b) {
  return Math.abs(measureVolume(intersect(a.solid, b.solid)))
}

module.exports = {
  cuboid, pin, disk, plate, tube, planarTube, ring, bolt, holeRow, boltCircle,
  part, overlap, extrude, polygon, hull, subtract, intersect, union,
  translate, rotateX, rotateY, rotateZ, measureVolume, measureBoundingBox, geom3,
  inch, turn,
}
