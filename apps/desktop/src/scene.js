import * as T from 'three'
import { OrbitControls } from 'three/addons/controls/OrbitControls.js'
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js'

// MuJoCo stays Z-up. Three's default capsule axis (+Y) is rotated into local +Z.
export function createScene(el, model) {
  const scene = new T.Scene()
  const camera = new T.PerspectiveCamera(33, 1, .02, 85)
  camera.up.set(0, 0, 1)
  const renderer = new T.WebGLRenderer({ antialias: true, alpha: false })
  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2))
  renderer.shadowMap.enabled = true
  renderer.shadowMap.type = T.PCFSoftShadowMap
  renderer.setClearColor(0xe4e9e9)
  el.appendChild(renderer.domElement)
  const controls = new OrbitControls(camera, renderer.domElement)
  controls.enableDamping = true
  controls.enablePan = false
  controls.maxPolarAngle = Math.PI * .485
  controls.minDistance = 1.15
  controls.maxDistance = 6
  const floor = new T.Mesh(new T.PlaneGeometry(200, 200),
    new T.MeshStandardMaterial({color:0xc9d2d2, roughness:1}))
  floor.receiveShadow = true
  scene.add(floor)
  scene.fog = new T.Fog(0xe4e9e9, 3.2, 9)
  const grid = new T.GridHelper(16, 64, 0x7d969c, 0x96a7ab)
  grid.rotation.x = Math.PI / 2
  grid.position.z = .001
  grid.material.transparent = true
  grid.material.opacity = .46
  scene.add(grid)
  const sun = new T.DirectionalLight(0xfff9ed, 2.45)
  sun.castShadow = true
  sun.shadow.mapSize.set(1536, 1536)
  Object.assign(sun.shadow.camera, {left:-2.2,right:2.2,top:2.2,bottom:-2.2,near:.1,far:16})
  sun.shadow.normalBias = .006
  const sky = new T.HemisphereLight(0xf5fbff, 0xbac7cd, 1.8)
  sky.position.set(0,0,1)
  const rim = new T.DirectionalLight(0xe4f7ff, 1.25)
  rim.position.set(-1, 3, 2)
  scene.add(sun, sun.target, sky, rim)

  const material = (color, metalness=.12) => new T.MeshStandardMaterial({color, roughness:.47, metalness})
  const ceramic = material(0xf3f2e9)
  const ink = material(0x243038, .36)
  const dark = material(0x101c23)
  const orange = material(0xff551d, .06)
  const silver = material(0x71868b, .65)
  const light = new T.MeshStandardMaterial({color:0x9cfff0, emissive:0x39ebcc, emissiveIntensity:1.2})
  const rounded = (x,y,z,r) => new RoundedBoxGeometry(x,y,z,4,r)
  function part(parent, geometry, mat, x=0, y=0, z=0) {
    const mesh = new T.Mesh(geometry,mat)
    mesh.position.set(x,y,z)
    mesh.castShadow = mesh.receiveShadow = true
    parent.add(mesh)
    return mesh
  }
  const pieces = model.geoms.map(({shape, name, size:[a,b,c]}) => {
    const group = new T.Group()
    scene.add(group)
    if (shape === 'box') {
      const body = name === 'shell'
      part(group,rounded(a*2,b*2,c*2,body?.062:.038),body?ceramic:ink)
      if (body) {
        part(group,rounded(.72,.305,.078,.028),ink,0,0,-.076)
        part(group,rounded(.116,.337,.222,.036),orange,.17,0,.002)
        part(group,rounded(.255,.193,.023,.011),dark,-.085,0,.11)
        for(let i=0;i<6;i++) part(group,rounded(.013,.142,.009,.004),silver,-.176+i*.036,0,.122)
        for(const s of [-1,1]) {
          part(group,rounded(.112,.009,.025,.004),ink,-.02,s*.163,.027)
          part(group,rounded(.049,.01,.012,.003),orange,-.041,s*.165,.027)
        }
      } else {
        for(const s of [-1,1]) part(group,rounded(.014,.059,.026,.007),light,.059,s*.065,.012)
      }
    } else if (shape === 'capsule') {
      const upper = name.endsWith('thigh')
      part(group,new T.CapsuleGeometry(a,2*b,8,24).rotateX(Math.PI/2),upper?ceramic:ink)
      const band = new T.CylinderGeometry(a*1.04,a*1.04,.042,32).rotateX(Math.PI/2)
      part(group,band,upper?orange:silver,0,0,upper?.065:-.057)
    } else if (name.endsWith('toe')) {
      part(group,new T.SphereGeometry(a,32,20),dark)
    } else {
      part(group,new T.SphereGeometry(a,32,20),ink)
      const side = name[1] === 'L' ? 1 : -1
      part(group,new T.CylinderGeometry(a*.82,a*.82,.04,36),silver,0,side*a*.75)
      part(group,new T.CylinderGeometry(a*.69,a*.69,.025,36),dark,0,side*a*.98)
      part(group,new T.CylinderGeometry(a*.40,a*.40,.012,36),orange,0,side*a*1.16)
    }
    return group
  })
  const center = new T.Vector3(0,0,.42)
  function reset(){
    controls.target.copy(center)
    camera.position.copy(center).add(new T.Vector3(1.33,-2.04,.91))
    controls.update()
  }
  reset()
  const resize = new ResizeObserver(() => {
    const {clientWidth:w,clientHeight:h} = el
    if (!w || !h) return
    renderer.setSize(w,h)
    camera.aspect = w/h
    camera.updateProjectionMatrix()
  })
  resize.observe(el)
  renderer.setAnimationLoop(() => {
    controls.update()
    renderer.render(scene, camera)
  })
  return {
    reset,
    grid(on){grid.visible=on},
    setFrame(f){
      f.poses.forEach(([x,y,z,w,qx,qy,qz],i) => {
        pieces[i].position.set(x,y,z)
        pieces[i].quaternion.set(qx,qy,qz,w)
      })
      const [x,y] = f.poses[0]
      camera.position.x += x-center.x
      camera.position.y += y-center.y
      center.set(x,y,.42)
      controls.target.copy(center)
      grid.position.set(Math.round(x),Math.round(y),.001)
      floor.position.set(x,y,0)
      sun.position.set(x+2,y-2.8,5)
      sun.target.position.set(x,y,0)
    },
    dispose(){
      resize.disconnect()
      renderer.setAnimationLoop(null)
      controls.dispose()
      scene.traverse(o=>{o.geometry?.dispose();o.material?.dispose()})
      sun.shadow.dispose()
      renderer.dispose()
      renderer.domElement.remove()
    }
  }
}
