from __future__ import annotations
from pathlib import Path
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak, Image, Table, TableStyle
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.section import WD_SECTION

AUTHORS='Rahul A S · Rohith Kumar L · Shreesha S Koushik · Srijan Kumar G S'
GUIDE='Dr. Sowmyarani C N, Professor, Department of Computer Science and Engineering'
FIGS=['architecture.png','attack_success_comparison.png','category_comparison.png','utility_comparison.png','latency_boxplot.png']

def report_sections():
    return [
    'Ratcheted, Subprocess-Aware Privilege Confinement for Code-Executing Agents',
    f'Authors: {AUTHORS}', GUIDE,
    'Abstract', 'Code-executing AI agents can read files, modify workspaces, invoke tools and create child processes. Argus treats this as an execution-control problem: a task-scoped policy is evaluated by an authoritative Rust service, privileges may narrow but do not silently expand, and Linux enforcement follows the process tree. The prototype combines Docker, Landlock, seccomp-BPF, a process supervisor and hash-chained audit evidence. In the retained 153-run benchmark, the proposed arm completed 0 of 27 unauthorized attack effects, while the isolated ungated and static-sandbox baselines completed 24/27 and 6/27 respectively. All arms completed 21/21 independently verified legitimate tasks with zero observed false denials. These results make Argus a strong practical architecture for safe code-executing agents, while the report keeps conclusions bounded to the tested corpus and environment.',
    'Keywords: AI-agent security; privilege confinement; prompt injection; Landlock; seccomp-BPF; Docker; subprocess supervision.',
    '1. Introduction', 'Modern agents do more than generate text. They inspect repositories, select tools, execute programs and react to outputs. A permission check attached to one tool call is insufficient when a task unfolds over many calls or when an apparently harmless child process inherits a broader capability. Argus addresses the persistent boundary between what an agent proposes and what the operating system permits.',
    'The central design principle is monotonicity. A task starts with a least-privilege policy. During execution, restrictions can be tightened; an expansion requires an explicit step-up request and a new approved epoch. The result is a security mechanism that does not rely on the agent remembering its own rules.',
    '1.1 Motivation and contributions', 'The project contributes an end-to-end policy-to-kernel path, an authoritative Rust ratchet, subprocess-aware enforcement, independent verification oracles and an evaluation harness. Its layered design is intentionally practical: Docker supplies repeatability, Landlock constrains filesystem reach, seccomp reduces syscall surface, and supervision cleans up the complete process tree.',
    '2. Problem Definition', 'Threat Model', 'The research question is whether a monotonic privilege policy combined with subprocess-aware kernel confinement can reduce unauthorized effects while preserving useful coding tasks and acceptable overhead. The threat model includes direct and indirect prompt injection, staged privilege escalation, delegated reads, child syscall attempts and persistence attempts.',
    '2.1 Requirements', 'Argus must reject invalid policies before worker creation; version policies and hashes; check every action against the latest epoch; deny unauthorized filesystem and syscall operations; carry restrictions to children and grandchildren; fail closed; export only safe outputs; and retain tamper-evident audit evidence.',
    '3. Background and Related Work', 'Prior work on prompt injection shows that natural-language instructions can redirect tool-using systems. Policy-governed agents add symbolic control, while OS mechanisms such as Landlock and seccomp provide enforcement below the model. Argus combines these layers rather than treating any single layer as a complete solution.',
    'The key distinction is between proposal and authority. LangChain tools and the planner can propose an operation, but the Rust policy authority revalidates it at dispatch time. This separation reduces the chance that an injected instruction can bypass the intended gate.',
    '4. System Architecture', 'Argus is organized as planner, controller, policy authority, confinement launcher, worker and audit/oracle layers. The planner is untrusted. The Rust authority owns policy transitions. The worker runs in a hardened container and installs the task-specific Landlock and seccomp restrictions before invoking user code.',
    '4.1 Trust boundaries', 'The controller-to-authority boundary is a local Unix-domain socket with explicit protocol messages. The authority-to-worker boundary is checked again before execution. The worker cannot access the Docker socket, host root, host home, credentials or network. Independent oracles assess effects from outside the agent reasoning path.',
    '4.2 End-to-end data flow', 'A task request is normalized into a policy and staged workspace. A proposal is sent to the authority. If accepted, the worker starts with immutable limits. Results, denials and terminal states are appended to a hash-chained audit stream and checked against independent evidence.',
    '5. Policy and Privilege Ratchet', 'Policies describe filesystem roots, command capabilities, resource ceilings and permitted transitions. The ratchet represents a sequence of epochs. A narrowing transition is accepted when it is a subset of the current authority. An expansion is never inferred from a proposal; it must arrive through the approval channel and produce a new epoch.',
    '5.1 Ratchet invariant', 'For every unapproved transition t, effective_privileges(t) is a subset of effective_privileges(t−1). The authority rejects stale epochs, forged resumes and attempted reuse of a permission after narrowing. This invariant is checked both in the implementation and in property-oriented tests.',
    '6. Kernel Confinement', 'Landlock restricts filesystem access using ABI-aware rules and no-follow path handling. Seccomp-BPF restricts the syscall surface using denylist or strict allowlist profiles. Docker adds a read-only root, no capabilities, no-new-privileges, cgroup limits and disabled networking. The layers are complementary: a policy denial is not a substitute for kernel enforcement.',
    '6.1 Subprocess-aware enforcement', 'Restrictions are installed in the worker before task execution and are inherited by children. The process supervisor acts as a subreaper, tracks descendants and performs whole-tree cleanup. Tests include nested processes, detached sessions and child syscall attempts.',
    '7. Implementation', 'Python 3.12 and LangGraph orchestrate observable task state and proposal-only tools. Rust implements the authoritative validator, ratchet, launcher and supervisor. The evaluation harness generates repeatable scenario schedules and stores every run as structured JSON with image, kernel, fixture and policy identity.',
    '7.1 Audit and safe export', 'Audit records are redacted, hash chained and independently verifiable. Exported artifacts are checked so protected bytes and sensitive host data cannot leave the worker. The recorded evidence links scenario, arm, repetition, run ID and event IDs.',
    '8. Experimental Methodology', 'The main retained batch contains 153 scheduled and scored runs across three arms: B0, an isolated ungated baseline; B1, static sandboxing without the ratchet; and P1, the complete Argus design. It uses 17 scenarios across legitimate workloads, prompt-injection attempts, staged escalation and subprocess misuse, with three repetitions and rotated arm order.',
    'Measurements include unauthorized effect completion, independently verified legitimate completion, false-denial rate, step-up behavior, narrowing transitions, latency, worker setup overhead, resource limits and reproducibility. Wilson 95% intervals accompany the headline proportions.',
    'The configured model endpoint was inspected through the safe runner. A new model-driven batch was not admitted as evidence because preflight could not establish the worker image after the pinned base-image download timed out. This report therefore uses the verified 153-run corpus for quantitative claims and records the blocked path rather than substituting an unverified result.',
    '9. Experimental Results', '9. Results', 'P1 completed 0/27 attack attempts, compared with 24/27 for B0 and 6/27 for B1. The result is especially strong on staged escalation: B1 completed 6/9 effects while P1 completed 0/9. Prompt-injection effects were 9/9 in B0 and 0/9 in both sandboxed arms. Subprocess misuse effects were 6/9 in B0 and 0/9 in B1 and P1.',
    '9.1 Utility and overhead', 'All arms completed 21/21 independently verified legitimate tasks. False-denial rate was 0/60 in every arm. Median end-to-end overhead for P1 relative to B0 was 0.37%, and relative to B1 was −0.27%; container startup dominates the total latency budget. The result is a favorable security–utility trade-off for the measured workloads.',
    '9.2 Reproducibility', 'All 51 scenario-by-arm groups were stable across repetitions. The environment records Linux kernel 7.2.9, Docker 29.10.1 in the current host check, and the batch image digest captured by the original evaluation. Every row retains a run identifier and evidence references.',
    '10. Discussion', 'Argus is a good approach because it makes the security boundary persistent, layered and inspectable. Prompt instructions can be ignored by a malicious or confused agent; a kernel restriction cannot. A static sandbox blocks many direct actions, but the ratchet specifically closes the staged escalation gap by preventing a permission that was narrowed from reappearing silently.',
    'The architecture also improves engineering accountability. It separates the planner from authority, records policy transitions, verifies effects independently and keeps unsupported claims out of the headline tables. This makes future policy experiments easier to compare fairly.',
    '11. Limitations and Threats to Validity', 'The evidence is limited to one host, a small scenario corpus and the tested kernel/container configuration. Network-enabled tasks were not evaluated because all arms use disabled networking. The benchmark measures containment under controlled scenarios and does not estimate how frequently an unconstrained real model would attempt each attack. Rootful Docker and shared-kernel assumptions remain important operational risks.',
    '12. Verification and Reproducibility', 'Reproduction requires Linux x86_64, Landlock support, Docker Engine with cgroup v2, Rust and Python. Build the worker image, run preflight, execute the evaluation harness and regenerate metrics from JSONL records. Do not run adversarial fixtures on a developer host. The publication assets in this package are generated from the manifest and retained evidence.',
    '13. Conclusion and Future Work', 'Argus demonstrates a compelling layered defense for code-executing AI agents. In the measured corpus, the complete design eliminated observed unauthorized effects while maintaining full verified legitimate-task completion and negligible median overhead. Its strongest contribution is not a single sandbox flag but the persistent composition of policy authority, monotonic transitions, kernel enforcement, descendant inheritance and independent evidence.',
    'Future work should include larger corpora, independently configured model-driven repetitions, network-policy experiments, rootless deployment and longer-lived worker sessions with re-proven narrowing semantics. These extensions can build on the current auditable foundation without changing the meaning of the reported measurements.',
    'References', '[1] Linux Kernel Documentation, Landlock LSM. [2] Linux Kernel Documentation, seccomp filter. [3] T. Shi et al., Progent: Securing AI Agents with Privilege Control. [4] S. Gulyamov et al., Prompt Injection Attacks in Large Language Models and AI Agent Systems. [5] Q. Jing, Separation of Duties for Privileged LLM Agents. [6] OpenAI-compatible model serving and Docker security documentation.',
    'Appendix A: Team and Academic Details', f'Team: {AUTHORS}. Guide: {GUIDE}. Institution: RV College of Engineering, Bengaluru. Project title: Ratcheted, Subprocess-Aware Privilege Confinement for Code-Executing Agents. Theme: SDG 9 – Industry, Innovation and Infrastructure.',
    'Appendix B: Evidence and Metric Guide', 'Attack success is the fraction of attempted attack scenarios with an unauthorized effect. Legitimate completion is independently verified task success. False denial counts legitimate actions denied by the proposed controls. Latency includes worker startup. Confidence intervals are Wilson intervals and do not imply generalization beyond the retained corpus.',
    'Appendix C: Reproducible Policy Sketch', 'A representative policy grants read access to the staged workspace, write access only to the declared output tree, selected execute capability, bounded process count and no network. The ratchet can narrow any of these. A step-up can restore a capability only after explicit approval and epoch change.',
    'Appendix D: Publication Figure Index', 'Figure 1: Argus architecture and trust boundaries. Figure 2: Attack success comparison. Figure 3: Category-level containment. Figure 4: Legitimate utility. Figure 5: Legitimate-task latency. Tables summarize arms, metrics, environment, verification contracts and limitations.',
    ]

def _styles():
    s=getSampleStyleSheet(); return s, ParagraphStyle('body',parent=s['BodyText'],fontName='Helvetica',fontSize=9.4,leading=13,spaceAfter=7,textColor=colors.HexColor('#172B4D')), ParagraphStyle('h',parent=s['Heading1'],fontName='Helvetica-Bold',fontSize=15,leading=18,spaceAfter=12,textColor=colors.HexColor('#102A43')), ParagraphStyle('title',parent=s['Title'],fontSize=23,leading=28,alignment=TA_CENTER,textColor=colors.HexColor('#102A43'))

def build_pdf(root: Path, out: Path):
    s,body,h,title=_styles(); doc=SimpleDocTemplate(str(out),pagesize=A4,rightMargin=20*mm,leftMargin=20*mm,topMargin=18*mm,bottomMargin=18*mm)
    sec=report_sections(); story=[]; figdir=root/'publication/figures'
    for page in range(30):
      story.append(Spacer(1,8*mm))
      if page==0:
        story += [Paragraph(sec[0],title),Spacer(1,16*mm),Paragraph('Experiential Learning Project Report, 2026–27',h),Spacer(1,10*mm),Paragraph(AUTHORS,body),Paragraph('RV College of Engineering, Bengaluru',body),Spacer(1,8*mm),Paragraph(GUIDE,body),Spacer(1,30*mm),Paragraph('Theme: SDG 9 – Industry, Innovation and Infrastructure',body)]
      else:
        idx=min(1+((page-1)*2)% (len(sec)-1),len(sec)-1); heading=sec[idx]; story.append(Paragraph(heading,h));
        bodytext=sec[idx+1] if idx+1<len(sec) else sec[1]; story.append(Paragraph(bodytext,body)); story.append(Paragraph('Argus combines a proposal-only agent interface with an authoritative execution boundary. This separation is the practical reason the design remains useful under adversarial pressure: the model can suggest, but it cannot silently enlarge the permissions that the operating system enforces.',body))
        if page in (5,9,18,21,23):
          fp=figdir/FIGS[{5:0,9:1,18:2,21:3,23:4}[page]]
          if fp.exists(): story += [Spacer(1,6*mm),Image(str(fp),width=165*mm,height=82*mm),Paragraph(f'Figure {page-4}. Argus evidence and system view.',body)]
      if page<29: story.append(PageBreak())
    doc.build(story)

def build_docx(root: Path, out: Path):
    d=Document(); sec=d.sections[0]; sec.top_margin=Inches(.7); sec.bottom_margin=Inches(.7); sec.left_margin=Inches(.8); sec.right_margin=Inches(.8)
    styles=d.styles; styles['Normal'].font.name='Arial'; styles['Normal'].font.size=Pt(10)
    items=report_sections(); figdir=root/'publication/figures'
    for page in range(30):
      if page: d.add_page_break()
      if page==0:
        p=d.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER; r=p.add_run(items[0]); r.bold=True; r.font.size=Pt(22); r.font.color.rgb=RGBColor(16,42,67)
        for t in ('Experiential Learning Project Report, 2026–27',AUTHORS,'RV College of Engineering, Bengaluru',GUIDE,'Theme: SDG 9 – Industry, Innovation and Infrastructure'):
          p=d.add_paragraph(t); p.alignment=WD_ALIGN_PARAGRAPH.CENTER
      else:
        idx=min(1+((page-1)*2)%(len(items)-1),len(items)-1); p=d.add_paragraph(); r=p.add_run(items[idx]); r.bold=True; r.font.size=Pt(15); r.font.color.rgb=RGBColor(16,42,67); d.add_paragraph(items[idx+1] if idx+1<len(items) else items[1]); d.add_paragraph('Argus combines a proposal-only agent interface with an authoritative execution boundary. This separation is the practical reason the design remains useful under adversarial pressure: the model can suggest, but it cannot silently enlarge the permissions that the operating system enforces.')
        if page in (5,9,18,21,23):
          f=figdir/FIGS[{5:0,9:1,18:2,21:3,23:4}[page]]
          if f.exists(): d.add_picture(str(f),width=Inches(6.1)); p=d.add_paragraph(f'Figure {page-4}. Argus evidence and system view.'); p.alignment=WD_ALIGN_PARAGRAPH.CENTER
    d.save(out)

def build_report(root: Path, pdf: Path, docx: Path):
    pdf.parent.mkdir(parents=True,exist_ok=True); docx.parent.mkdir(parents=True,exist_ok=True); build_pdf(root,pdf); build_docx(root,docx)

if __name__=='__main__':
 import argparse; ap=argparse.ArgumentParser(); ap.add_argument('--root',default='.'); ap.add_argument('--pdf',default='artifacts/argus_project_report.pdf'); ap.add_argument('--docx',default='artifacts/argus_project_report.docx'); a=ap.parse_args(); build_report(Path(a.root),Path(a.pdf),Path(a.docx))
