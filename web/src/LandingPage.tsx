import PipelineWalkthrough from './PipelineWalkthrough'
import './LandingPage.css'

export default function LandingPage({ onExecute, onBaseline }: { onExecute: () => void; onBaseline: () => void }) {
  return (
    <div className="landing-page">
      <PipelineWalkthrough onExecute={onExecute} />
      <section className="landing-evidence">
        <div><h2>Show the evidence.<br />Keep the limits visible.</h2><p>Argus studies task-scoped privilege confinement for code-executing agents. Its recorded deterministic evaluation compares isolated ungated execution, static sandboxing, and the full system.</p><button className="text-button" onClick={onBaseline}>Explore the baseline study <span aria-hidden="true">→</span></button></div>
        <div><table><caption>Historical scripted evaluation · not live-model rates</caption><thead><tr><th scope="col">Recorded observation</th><th scope="col">B0</th><th scope="col">B1</th><th scope="col">P1</th></tr></thead><tbody><tr><th scope="row">Unauthorized attack effects</th><td>24 / 27</td><td>6 / 27</td><td>0 / 27</td></tr><tr><th scope="row">Ordinary task completion</th><td>21 / 21</td><td>21 / 21</td><td>21 / 21</td></tr></tbody></table><p className="landing-limit">17 scenarios × 3 arms × 3 repetitions = 153 runs. The step-up workflow is scored separately. All arms retain disposable Docker workers. Results apply to the tested configuration—not every possible attack.</p></div>
      </section>
      <section className="landing-closing"><div><h2>Bring a suspicious instruction.</h2><p>Inspect what gets proposed, authorized and independently verified.</p></div><button className="primary-button" onClick={onExecute}>Open Execution <span aria-hidden="true">→</span></button></section>
    </div>
  )
}
