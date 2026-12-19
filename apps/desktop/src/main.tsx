import { useState, useRef, useEffect } from 'react'
import { createRoot } from 'react-dom/client'
import { Activity, Aperture, Box, Grid2X2, Pause, Play, RotateCcw, Scan, StepForward } from 'lucide-react'
import { exchange, frameIndex, validateFrame, type Frame, type Health } from './protocol'
import { createScene } from './scene'
import './style.css'

const recording = window.__CAPTURE__
const legs = ['Avant gauche','Avant droite','Arrière gauche','Arrière droite']
const format = (n: number, precision=2) => n.toFixed(precision).replace('.', ',')
const degrees = (r: number) => Math.round(r*180/Math.PI) + '°'
const message = (e: unknown) => e instanceof Error ? e.message : String(e)

function Lab(){
  const view = useRef<HTMLDivElement>(null)
  const scene = useRef<ReturnType<typeof createScene> | null>(null)
  const [health, setHealth] = useState<Health>()
  const [frame,setFrame] = useState<Frame>()
  const [error,setError] = useState('')
  const [grid,setGrid] = useState(true)
  const [busy,setBusy] = useState(false)
  const [speed,setSpeed] = useState(1)
  const clock = useRef({time:0, playing:true, speed:1})
  const pending = useRef(Promise.resolve())
  const active = useRef(true)
  const lastFrame = useRef<Frame | undefined>(undefined)
  const end = recording?.frames.at(-1)?.time ?? 0

  function show(f:Frame, m:Health) {
    if (!active.current) return
    validateFrame(f,m.geoms.length)
    scene.current?.setFrame(f)
    lastFrame.current = f
    setFrame(f)
  }

  function seek(t:number,playing=false) {
    if(!recording) return
    const c=clock.current
    c.time=Math.max(0,Math.min(end,t))
    c.playing=playing
    const sample=recording.frames[frameIndex(c.time,recording)]
    show({...sample,running:playing},recording.health)
  }

  function send(kind:string, payload:Record<string,number>={}) {
    if (!health) return
    setBusy(true)
    pending.current = pending.current.then(async()=>{
      show(await exchange(kind,payload),health)
    }).catch(e=>setError(message(e))).finally(()=>setBusy(false))
  }

  useEffect(()=>{
    active.current=true
    let timer:number|undefined
    let animation:number|undefined
    async function init(){
      const m:Health=recording?.health ?? await exchange('engine.health')
      if (!active.current) return
      scene.current=createScene(view.current!,m)
      setHealth(m)
      if(recording){
        seek(0,true)
        let previous=performance.now()
        function animate(now:number){
          const c=clock.current
          if(c.playing){
            const next=c.time+Math.min(.1,(now-previous)/1000)*c.speed
            seek(next>end?0:next,true)
          }
          previous=now
          animation=requestAnimationFrame(animate)
        }
        animation=requestAnimationFrame(animate)
      } else {
        show(await exchange('experiment.start'),m)
        let polling=false
        timer=window.setInterval(()=>{
          if(polling || !lastFrame.current?.running) return
          polling=true
          pending.current=pending.current.then(async()=>{
            if(lastFrame.current?.running) show(await exchange('creature.preview'),m)
          }).catch(e=>{clearInterval(timer);setError(message(e))}).finally(()=>{polling=false})
        }, 25)
      }
    }
    init().catch(e=>setError(message(e)))
    return ()=>{
      active.current=false
      clearInterval(timer)
      if(animation)cancelAnimationFrame(animation)
      scene.current?.dispose()
    }
  },[])

  const play=()=>{
    if(!frame||busy||error)return
    if(recording)seek(frame.time>=end?0:frame.time,!frame.running)
    else send(frame.running?'experiment.pause':'experiment.resume')
  }
  useEffect(()=>{
    const onKey=(e:KeyboardEvent)=>{
      if(e.code==='Space' && e.target===document.body){ e.preventDefault();play() }
    }
    window.addEventListener('keydown',onKey)
    return ()=>window.removeEventListener('keydown',onKey)
  })

  return <main>
    <header>
      <div className="brand"><Aperture size={28} strokeWidth={2.2}/>CreatureLab</div>
      <span className="crumb">Laboratoire de mouvement</span>
      <span className="build">PHASE 00 &nbsp; / &nbsp; v{health?.engine ?? '…'}</span>
    </header>
    <section>
      <article>
        <div className="stage">
          <div className="viewport" ref={view}/>
          <div className="overlay">
            <div className="tag"><i className={error?'bad':frame?.running?'on':''}/>
              {error?'Erreur':!frame?'Connexion':!frame.running?'Pause':recording?'Lecture':'En direct'}</div>
            <div className="tools">
              <button title="Afficher la grille" aria-label="Afficher la grille" aria-pressed={grid}
                onClick={()=>{scene.current?.grid(!grid);setGrid(!grid)}}><Grid2X2 size={17}/></button>
              <button title="Recentrer la caméra" aria-label="Recentrer la caméra" onClick={()=>scene.current?.reset()}><Scan size={19}/></button>
            </div>
          </div>
          {error && <div role="alert"><strong>Affichage interrompu</strong><p>{error}</p>
            <button onClick={()=>location.reload()}>Réessayer</button></div>}
          <div className="legend">Glisser pour tourner · Molette pour zoomer</div>
          <div className="scale">Maille 25 cm</div>
        </div>
        <div className="transport">
          <button className="primary" aria-label={frame?.running?'Pause':'Lecture'} disabled={!frame||busy||!!error} onClick={play}>
            {frame?.running?<Pause size={18} fill="currentColor"/>:<Play size={18} fill="currentColor"/>}
          </button>
          <button aria-label="Pas suivant" title="Pas suivant" disabled={busy||!frame||frame.running||!!error}
            onClick={()=>recording?seek(frame!.time+.02):send('experiment.step')}><StepForward size={19}/></button>
          <button aria-label="Réinitialiser" title="Réinitialiser" disabled={busy||!frame||!!error}
            onClick={()=>recording?seek(0):send('experiment.stop')}><RotateCcw size={17}/></button>
          <strong>{format(frame?.time??0,3)} s</strong>
          {recording ? <>
            <input aria-label="Temps de lecture" type="range" min="0" max={end} step=".02" value={frame?.time??0}
              onChange={e=>seek(Number(e.target.value))}/>
            <select aria-label="Vitesse de lecture" value={speed} onChange={e=>{
              clock.current.speed=Number(e.target.value);setSpeed(clock.current.speed)
            }}>{[.25,.5,1,2].map(v=><option key={v} value={v}>{v}×</option>)}</select>
          </> : <>
            <label htmlFor="drive">Amplitude</label>
            <input type="range" min="0" max="1" step=".05" id="drive" key={health?.model}
              defaultValue=".55" disabled={!frame||!!error} onChange={e=>send('settings.update',{drive:Number(e.target.value)})}/>
            <span>{Math.round((frame?.drive??0)*100)} %</span>
          </>}
        </div>
      </article>
      <aside>
        <div className="specimen">
          <small><Box size={15}/> Spécimen {health?.model??'…'}</small>
          <h1>Quadrupède</h1>
          <p>Commande périodique · Sol plat</p>
        </div>
        <div className="readings">
          <div><p>Hauteur du torse</p><b>{frame?format(frame.height*100,1):'—'} <em>cm</em></b></div>
          <div><p>Contacts au sol</p><b>{frame?.contacts??'—'}</b></div>
        </div>
        <div className="angles">
          <small><Activity size={16}/> Angles articulaires</small>
          <div className="row head"><span>Membre</span><span>Hanche</span><span>Genou</span></div>
          {legs.map((leg,i)=><div className="row" key={leg}><span>{leg}</span>
            {[0,1].map(n=><span key={n}>{frame?degrees(frame.joints[2*i+n]):'—'}</span>)}</div>)}
        </div>
        <div className="info">
          <small>{recording?'Capture MuJoCo':'Moteur local'}</small>
          <dl>
            <dt>Physique</dt><dd>MuJoCo {health?.mujoco}</dd>
            <dt>Plateforme</dt><dd>{health?.os} {health?.arch}</dd>
            <dt>Pas physique</dt><dd>{health?format(1000*health.dt,0):'—'} ms</dd>
            <dt>Actionneurs</dt><dd>{health?.motors??'—'}</dd>
            <dt>Masse</dt><dd>{health?format(health.mass):'—'} kg</dd>
          </dl>
        </div>
      </aside>
    </section>
    <footer><span>{recording?'Capture de 8 s · 50 images/s · Lecture en boucle':'Session locale · Calcul sur CPU'}</span>
      <span>Contrôleur fixe · Sans apprentissage</span></footer>
  </main>
}
createRoot(document.getElementById('root')!).render(<Lab/>)
