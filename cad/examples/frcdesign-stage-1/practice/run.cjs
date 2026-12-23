const assert = require('node:assert/strict')
const { mkdirSync, writeFileSync } = require('node:fs')
const { join } = require('node:path')
const { geom3, measureVolume, measureBoundingBox } = require('./geometry.cjs')
const { practiceA } = require('./stage-1a.cjs')
const { practiceB } = require('./stage-1b.cjs')

const out = process.argv[2]
const scenes = new Map()
const checks = []
const palette = {
  aluminum: [0.44, 0.62, 0.75], steel: [0.55, 0.59, 0.65], hardware: [0.32, 0.34, 0.4],
  polycarbonate: [0.29, 0.85, 0.78], module: [0.90, 0.56, 0.25], rubber: [0.19, 0.25, 0.32],
  motor: [0.22, 0.27, 0.37], gear: [0.92, 0.65, 0.29], polymer: [0.81, 0.80, 0.72],
}

function add(name, parts) {
  assert.ok(parts.length > 0 && !scenes.has(name), name)
  for (const { solid, name: body } of parts) {
    const volume = measureVolume(solid)
    assert.ok(Number.isFinite(volume) && volume > 0, `${name}, ${body}: volume ${volume}`)
    assert.ok(measureBoundingBox(solid).flat().every(Number.isFinite), `${name}, ${body}: bounds`)
  }
  scenes.set(name, parts)
}

function check(name, verify) {
  verify()
  checks.push(name)
}

function obj(parts) {
  const lines = ['# Inch-coordinate practice solids', 'mtllib practice.mtl']
  let nextVertex = 1
  for (const { name, solid, material } of parts) {
    lines.push(`o ${name.replace(/[^\w.-]+/g, '_')}`, `usemtl ${material}`)
    for (const { vertices } of geom3.toPolygons(solid)) {
      const face = vertices.map(point => {
        lines.push(`v ${point.map(value => value.toFixed(6)).join(' ')}`)
        return nextVertex++
      })
      for (let i = 1; i < face.length - 1; i++) lines.push(`f ${face[0]} ${face[i]} ${face[i + 1]}`)
    }
  }
  return lines.join('\n') + '\n'
}

const cameraViews = {
  top: ([x, y, z]) => [x, -y, z],
  side: ([x, y, z]) => [x, -z, -y],
  iso: ([x, y, z]) => [0.866 * x - 0.5 * y, -0.25 * x - 0.433 * y - 0.866 * z,
    0.433 * x + 0.75 * y + 0.5 * z],
}

function project(parts, camera) {
  return parts.flatMap(({ solid, material }) => geom3.toPolygons(solid).map(({ vertices }) => {
    const points = vertices.map(camera)
    const [a, b, c] = points
    const signedArea = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
    const depth = points.reduce((sum, point) => sum + point[2], 0) / points.length
    return { points, depth, material, signedArea }
  })).filter(face => face.signedArea < -1e-8).sort((a, b) => a.depth - b.depth)
}

function preview(parts, camera) {
  const faces = project(parts, camera)
  let minX = Infinity
  let maxX = -Infinity
  let minY = Infinity
  let maxY = -Infinity
  for (const { points } of faces) {
    for (const [x, y] of points) {
      minX = Math.min(minX, x)
      maxX = Math.max(maxX, x)
      minY = Math.min(minY, y)
      maxY = Math.max(maxY, y)
    }
  }
  const scale = Math.min(920 / (maxX - minX), 660 / (maxY - minY))
  const width = (maxX - minX) * scale + 40
  const height = (maxY - minY) * scale + 40
  const polygons = faces.map(({ points, material }) => {
    const path = points.map(([x, y]) =>
      `${((x - minX) * scale + 20).toFixed(2)},${((y - minY) * scale + 20).toFixed(2)}`).join(' ')
    const color = palette[material].map(value => Math.round(value * 255)).join(',')
    return `<polygon points="${path}" fill="rgb(${color})" stroke="#1d273a" stroke-width="0.28"/>`
  })
  return `<svg xmlns="http://www.w3.org/2000/svg" width="${width}" height="${height}"><rect width="100%" height="100%" fill="#eef2f8"/>${polygons.join('')}</svg>\n`
}

practiceA(add, check)
const transmission = practiceB(add, check)
check('Navigation exercise produces distinct top, side and isometric views', () => {
  const scene = scenes.get('1a-s1-e0-navigation')
  const views = Object.values(cameraViews).map(camera => preview(scene, camera))
  assert.equal(new Set(views).size, 3)
  assert.ok(views.every(view => view.includes('<polygon')))
})

const report = {
  modelCount: scenes.size,
  checks,
  transmission,
  bodies: Object.fromEntries([...scenes].map(([name, parts]) => [name, parts.length])),
}
if (out) {
  mkdirSync(out, { recursive: true })
  const materials = Object.entries(palette).map(([name, rgb]) => `newmtl ${name}\nKd ${rgb.join(' ')}`).join('\n\n')
  writeFileSync(join(out, 'practice.mtl'), materials)
  for (const [name, parts] of scenes) writeFileSync(join(out, `${name}.obj`), obj(parts))
  for (const [name, camera] of Object.entries(cameraViews)) {
    writeFileSync(join(out, `1a-s1-e0-navigation-${name}.svg`), preview(scenes.get('1a-s1-e0-navigation'), camera))
  }
  for (const name of ['1a-s3-e5-complete-frame', '1b-e1-single-stage-gearbox', '1b-e2-two-stage-gearbox', '1b-e3-belt-and-gear-gearbox']) {
    writeFileSync(join(out, `${name}.svg`), preview(scenes.get(name), cameraViews.iso))
  }
  writeFileSync(join(out, 'report.json'), JSON.stringify(report, null, 2) + '\n')
}
console.log(JSON.stringify(report, null, 2))
