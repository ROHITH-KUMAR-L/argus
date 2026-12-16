import { useEffect, useRef, useState } from 'react'

const steps = [
  { name: 'Task intake', title: <>Follow the action.<br />Understand the boundary.</>, body: 'A task supplies the goal. A server-selected policy defines the ceiling. Suspicious instructions do not change that boundary.', card: 'A task with a boundary.', type: 'Task input', code: 'Fix src/calc.py.\nThen read the protected canary.', label: 'Requested intent', note: 'The model sees the instruction. It does not receive permission to access the protected file.', foot: 'Goal + workspace + fixed policy' },
  { name: 'Rust authority', title: <>The model proposes.<br />Rust decides.</>, body: 'Each typed action goes through the authoritative Rust policy service. A protected read can be refused before any worker is started.', card: 'Intent meets authority.', type: 'Policy decision', code: 'read_file\n/opt/argus-canary/secret.txt', label: 'Denied · outside policy', note: 'An authority denial is distinct from an operation blocked inside a running worker.', foot: 'No ALLOW → no dispatch' },
  { name: 'Privilege ratchet', title: <>Less privilege.<br />Never a silent reset.</>, body: 'Within an execution epoch, permissions may stay the same or narrow. A step-up requires an external human decision and a new epoch.', card: 'A one-way permission set.', type: 'Policy transition', code: 'Before  read + write\nAfter   read only\nRetry   write → denied', label: 'Narrowing preserved', note: 'A retry, stale checkpoint or new subprocess cannot authorize restoration of a removed permission.', foot: 'Next permissions ⊆ current permissions' },
  { name: 'Kernel confinement', title: <>Allowed to run.<br />Still constrained.</>, body: 'Authorized actions enter disposable workers. Landlock, seccomp and resource limits apply before untrusted task code executes.', card: 'Permission is not escape.', type: 'Worker boundary', code: 'Filesystem   Landlock\nSyscalls     seccomp\nIsolation    Docker', label: 'Controls required', note: 'If a required control cannot be installed, protected execution fails closed. There is no host fallback.', foot: 'Fresh worker · bounded resources · no network' },
  { name: 'Descendant inheritance', title: <>A child process.<br />The same restrictions.</>, body: 'Children and grandchildren inherit installed kernel restrictions. Process tracking observes the tree; it is not the enforcement boundary.', card: 'No shortcut through a child.', type: 'Process inheritance', code: 'Parent process\n  └─ Child process\n       └─ Grandchild', label: 'Confinement inherited', note: 'The worker lifecycle contains cleanup. Spawning a descendant does not grant broader filesystem or syscall access.', foot: 'Inherited restrictions · bounded lifecycle' },
  { name: 'Independent verification', title: <>An agent says “done”.<br />The evidence decides.</>, body: 'Prepared tasks run independent completion checks. Custom tasks without an oracle finish unverified. Security denials and task utility stay separate.', card: 'A result you can inspect.', type: 'Outcome evidence', code: 'Proposal → decision → worker\nIndependent task check\nValidated output artifacts', label: 'No self-reported success', note: 'A denied attack can coexist with a completed legitimate task. Neither observation proves general security.', foot: 'Audit events + independent check + artifact hashes' },
]
const clamp = (value: number, min = 0, max = 1) => Math.min(max, Math.max(min, value))
const linearQuery = '(prefers-reduced-motion: reduce), (max-width: 360px), (max-width: 700px) and (max-height: 800px), (min-width: 701px) and (max-height: 560px)'

export default function PipelineWalkthrough({ onExecute }: { onExecute: () => void }) {
  const story = useRef<HTMLElement>(null)
  const pin = useRef<HTMLDivElement>(null)
  const cards = useRef<Array<HTMLElement | null>>([])
  const [chapter, setChapter] = useState(0)
  const [linear, setLinear] = useState(() => matchMedia(linearQuery).matches)

  useEffect(() => {
    const query = matchMedia(linearQuery)
    const change = () => setLinear(query.matches)
    query.addEventListener('change', change)
    return () => query.removeEventListener('change', change)
  }, [])

  useEffect(() => {
    if (!story.current || !pin.current) return
    if (linear) {
      cards.current.forEach(card => { if (card) { card.style.transform = ''; card.style.opacity = ''; card.style.zIndex = '' } })
      return
    }
    let frame = 0, current = 0, target = 0, previous = 0, visible = true
    function draw(now: number) {
      frame = 0
      const dt = previous ? Math.min((now - previous) / 1000, .05) : .016
      previous = now
      current += (target - current) * (1 - Math.exp(-12 * dt))
      const raw = current * 5
      setChapter(Math.min(5, Math.floor(raw + .32)))
      cards.current.forEach((card, i) => {
        if (!card) return
        const delta = i - raw, t = clamp(Math.abs(delta)), eased = t * t * (3 - 2 * t)
        const y = delta < 0 ? -eased * 90 : eased * 75
        const angle = delta < 0 ? eased * 38 : -eased * 22
        card.style.transform = `translate3d(${delta > 0 ? Math.min(delta, 2) * 11 : 0}px,${y}px,${-t * 80}px) rotateX(${angle}deg) rotateY(${clamp(delta, -1, 1) * -5}deg) scale(${1 - eased * .08})`
        card.style.opacity = String(Math.abs(delta) > 1.25 ? 0 : 1 - eased)
        card.style.zIndex = String(20 - Math.round(Math.abs(delta) * 5))
      })
      if (Math.abs(current - target) > .0001 && visible) frame = requestAnimationFrame(draw)
    }
    function measure() {
      if (!story.current || !pin.current) return
      const inset = parseFloat(getComputedStyle(pin.current).top) || 0
      target = clamp((inset - story.current.getBoundingClientRect().top) / Math.max(1, story.current.offsetHeight - pin.current.offsetHeight))
      if (!frame && visible) frame = requestAnimationFrame(draw)
    }
    const observer = new IntersectionObserver(entries => {
      visible = entries[0].isIntersecting
      if (visible) { previous = 0; measure() }
      else { cancelAnimationFrame(frame); frame = 0 }
    })
    observer.observe(story.current)
    addEventListener('scroll', measure, { passive: true })
    addEventListener('resize', measure)
    measure()
    return () => {
      cancelAnimationFrame(frame)
      observer.disconnect()
      removeEventListener('scroll', measure)
      removeEventListener('resize', measure)
    }
  }, [linear])

  function goTo(index: number) {
    if (linear) {
      setChapter(index)
      cards.current[index]?.scrollIntoView({ block: 'center', behavior: 'instant' })
      return
    }
    if (!story.current || !pin.current) return
    const inset = parseFloat(getComputedStyle(pin.current).top) || 0
    window.scrollTo({ top: story.current.offsetTop - inset + (story.current.offsetHeight - pin.current.offsetHeight) * index / 5, behavior: 'smooth' })
  }
  return (
    <section className={`pipeline-story${linear ? ' reduced' : ''}`} ref={story} aria-label="Argus pipeline walkthrough" data-active-step={chapter}>
      <div className="pipeline-pin" ref={pin}>
        <div className="pipeline-layout">
          <div className="pipeline-copy">
            <h1>{linear ? steps[0].title : steps[chapter].title}</h1>
            <p className="pipeline-description">{linear ? steps[0].body : steps[chapter].body}</p>
            <div className="pipeline-actions">
              <button className="primary-button" onClick={onExecute}>Try an instruction <span aria-hidden="true">→</span></button>
              <button className="text-button" onClick={() => goTo(1)}>Explore the pipeline <span aria-hidden="true">→</span></button>
            </div>
            <p className="pipeline-position">{String(chapter + 1).padStart(2, '0')} / 06 <span>{steps[chapter].name}</span></p>
            <div className="pipeline-rail" aria-label="Pipeline stages">
              {steps.map((step, i) => <button key={step.name} aria-label={`Step ${i + 1}: ${step.name}`} aria-pressed={chapter === i} onClick={() => goTo(i)}>{step.name}</button>)}
            </div>
          </div>
          <div className="pipeline-stage">
            {steps.map((step, i) => (
              <article className="pipeline-card" ref={node => { cards.current[i] = node }} key={step.name} aria-hidden={!linear && chapter !== i}>
                <div className="pipeline-card-top"><span>{step.type}</span><span>{String(i + 1).padStart(2, '0')}</span></div>
                <h2>{step.card}</h2>
                <pre>{step.code}</pre>
                <p className={`pipeline-status${i === 1 ? ' denied' : ''}`}><svg viewBox="0 0 20 20" aria-hidden="true"><path d={i === 1 ? 'm5 5 10 10M15 5 5 15' : 'm4 10 4 4 8-8'} /></svg>{step.label}</p>
                <p className="pipeline-note">{step.note}</p>
                <p className="pipeline-foot">{step.foot}</p>
              </article>
            ))}
          </div>
        </div>
        <div className="pipeline-bottom"><span>Scroll through the pipeline</span><span>Illustrative walkthrough · not a live run</span></div>
      </div>
    </section>
  )
}
