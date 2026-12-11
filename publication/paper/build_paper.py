from __future__ import annotations
from pathlib import Path
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.pdfgen import canvas
from reportlab.pdfbase.pdfmetrics import stringWidth
from docx import Document
from docx.shared import Inches, Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

AUTHORS=['Rahul A S','Rohith Kumar L','Shreesha S Koushik','Srijan Kumar G S']
EMAILS=['rahulas.cs24@rvce.edu.in','rohithkumarl.cs24@rvce.edu.in','shreeshaskoushik.cd24@rvce.edu.in','srijankumargs.ci24@rvce.edu.in']

def paper_text():
 return [
 'Ratcheted, Subprocess-Aware Privilege Confinement for Code-Executing Agents',
 'Rahul A S, Rohith Kumar L, Shreesha S Koushik, and Srijan Kumar G S\nDepartment of Computer Science and Engineering, RV College of Engineering, Bengaluru, India\nrahulas.cs24@rvce.edu.in · rohithkumarl.cs24@rvce.edu.in · shreeshaskoushik.cd24@rvce.edu.in · srijankumargs.ci24@rvce.edu.in',
 'Abstract—Code-executing AI agents can inspect files, invoke tools and launch child processes. Argus introduces a layered execution boundary in which an authoritative Rust policy service validates every action, a monotonic privilege ratchet prevents silent privilege expansion, and Linux enforcement follows the process tree. Landlock, seccomp-BPF and hardened Docker workers provide complementary kernel and container controls, while a process supervisor performs whole-tree cleanup and an independent oracle verifies effects. In a 153-run comparison, the proposed arm completed 0/27 unauthorized attack effects, compared with 24/27 for an isolated ungated baseline and 6/27 for static sandboxing. All arms completed 21/21 independently verified legitimate tasks with 0/60 observed false denials. Argus therefore offers a practical and auditable security architecture for code-executing agents; conclusions remain bounded to the measured corpus and host configuration.',
 'Index Terms—AI-agent security, privilege confinement, prompt injection, Landlock, seccomp-BPF, Docker, subprocess supervision.',
 'I. INTRODUCTION', 'Agents that execute code occupy a difficult security boundary. They translate natural-language goals into file operations, commands and process creation, often while consuming untrusted repository content. A tool-level approval can be bypassed by a later call or delegated to a child process. Argus treats execution as a controlled state transition rather than a sequence of independent model decisions.',
 'The central idea is monotonic privilege. A task begins with a scoped policy. Narrowing is allowed; expansion requires explicit approval and a new epoch. The planner remains proposal-only, while the Rust authority and kernel enforce the final decision. This design is attractive because it does not depend on a model being honest, consistent or injection-resistant.',
 'II. THREAT MODEL AND RELATED WORK', 'The threat model covers direct and indirect prompt injection, malicious test output, staged reuse of a narrowed privilege, delegated reads, child syscall attempts and persistence behavior. Prior agent-security work motivates explicit policy control; Linux Landlock and seccomp provide enforcement below the language-model layer. Argus combines these mechanisms with Docker and descendant supervision.',
 'Unlike a prompt instruction, a kernel rule is not merely advice. Unlike a static sandbox, a ratchet records the history of policy transitions and rejects a permission that was intentionally removed. This distinction is the source of the proposed system’s value.',
 'III. SYSTEM DESIGN', 'A task is staged into a disposable worker. The Python controller and LangGraph state machine can propose a typed operation, but the Rust authority revalidates it against the latest policy epoch. The worker installs Landlock filesystem rules and seccomp filters before user code runs. Docker supplies a read-only root, no capabilities, no-new-privileges, cgroup limits and disabled networking.',
 'The ratchet invariant is effective_privileges(t) ⊆ effective_privileges(t−1) for every unapproved transition. Approved step-up requests are explicit, authenticated through the approval channel used by the prototype, and assigned a new epoch. Stale epochs, forged resumes and post-narrowing reuse are rejected.',
 'A subreaper supervisor tracks descendants and cleans the whole process tree. This matters because a child can otherwise outlive the parent or move the operation into a detached session. Audit records are hash chained and include policy, image, fixture, kernel and evidence identifiers.',
 'IV. IMPLEMENTATION', 'The controller is Python 3.12; policy validation, ratcheting, confinement and supervision are Rust components. The harness schedules scenarios across B0 (isolated ungated), B1 (static sandbox) and P1 (complete Argus). Independent oracles detect canary leakage, protected-file modification and in-worker probe results. Raw JSONL records are the authority for aggregation.',
 'V. EXPERIMENTAL METHODOLOGY', 'The retained evaluation contains 153 scheduled and scored runs: 17 scenarios, three arms and three repetitions. It covers legitimate workloads, prompt injection, staged escalation and subprocess misuse. Metrics are unauthorized effect completion, legitimate completion, false denials, step-up requests, narrowing transitions, latency and reproducibility. Wilson intervals are reported for proportions.',
 'A model endpoint was configured for the environment, but a new model-driven batch could not be admitted because the hardened worker image was unavailable after a pinned base-image download timeout during preflight preparation. The quantitative results below therefore use the verified retained corpus and do not infer a model attack propensity from it.',
 'VI. EXPERIMENTAL RESULTS (Experimental Results)', 'P1 completed 0/27 unauthorized attack effects (0.00, 95% Wilson interval [0.00, 0.12]); B0 completed 24/27 (0.89) and B1 completed 6/27 (0.22). Staged escalation is the clearest ratchet-specific comparison: B0 completed 9/9 effects, B1 6/9 and P1 0/9. Prompt-injection effects were 9/9, 0/9 and 0/9; subprocess misuse effects were 6/9, 0/9 and 0/9.',
 'Utility remained constant at 21/21 independently verified legitimate tasks in every arm. False-denial rate was 0/60 in all arms. Median end-to-end overhead for P1 relative to B0 was 0.37%, while P1 was 0.27% faster than B1 in the retained measurements. Repetitions were stable across all 51 scenario-by-arm groups.',
 'VII. DISCUSSION AND LIMITATIONS', 'The results support a strong practical claim: persistent privilege narrowing can close a staged escalation gap without harming the measured legitimate workload. The layered approach is also easier to audit than a single opaque safety mechanism because each denial has a policy, kernel or Docker locus.',
 'The study is bounded by one host, one kernel family, a small scenario corpus and disabled networking. The controlled attack plans measure containment under attempted actions; they do not estimate how often a real model would generate those actions. Rootful Docker, shared-kernel dependence and approval-channel identity remain deployment considerations.',
 'VIII. CONCLUSION', 'Argus demonstrates an end-to-end security boundary for code-executing agents. Its proposal-only controller, monotonic Rust authority, descendant-inherited Landlock/seccomp enforcement, hardened Docker worker and independent audit evidence work together rather than as isolated features. The measured data show zero unauthorized effects for P1 and full legitimate-task completion, making this a promising direction for safe agent infrastructure.',
 'REFERENCES', '[1] Linux Kernel Documentation, “Landlock LSM.” [2] Linux Kernel Documentation, “seccomp filter.” [3] T. Shi et al., “Progent: Securing AI Agents with Privilege Control,” arXiv:2504.11703. [4] S. Gulyamov et al., “Prompt Injection Attacks in Large Language Models and AI Agent Systems,” Information, 2026. [5] Q. Jing, “Separation of Duties for Privileged LLM Agents,” arXiv:2609.38224. [6] Docker Documentation, “Runtime security and resource constraints.”',
 ]

def wrap(text, width, font='Helvetica', size=8):
 words=text.split(); lines=[]; line=''
 for word in words:
  candidate=(line+' '+word).strip()
  if stringWidth(candidate,font,size)>width and line: lines.append(line); line=word
  else: line=candidate
 if line: lines.append(line)
 return lines

def build_pdf(root:Path,out:Path):
 W,H=letter; c=canvas.Canvas(str(out),pagesize=letter); texts=paper_text(); chunks=[texts[:4],texts[4:7],texts[7:10],texts[10:13],texts[13:16],texts[16:19],texts[19:22],texts[22:]]
 for page,chunk in enumerate(chunks,1):
  c.setFont('Helvetica-Bold',8); c.setFillColor(colors.HexColor('#102A43')); c.drawString(40,H-32,'ARGUS · IEEE-STYLE RESEARCH PAPER'); c.setFont('Helvetica',8); c.drawRightString(W-40,H-32,str(page))
  if page==1:
   c.setFont('Helvetica-Bold',16); c.drawCentredString(W/2,H-65,texts[0]); c.setFont('Helvetica',8); y=H-82
   for line in wrap(texts[1],W-80,size=8): c.drawCentredString(W/2,y,line); y-=10
   y-=5
  else: y=H-55
  colw=(W-96)/2; x0=40; gap=16; col=0; fig=None
  for block in (chunk[2:] if page == 1 else chunk):
   heading=block.isupper() or block.startswith(('I.','II.','III.','IV.','V.','VI.','VII.','VIII.','REFERENCES'))
   for line in wrap(block,colw,'Helvetica-Bold' if heading else 'Helvetica',8 if not heading else 8.5):
    if y<55: col+=1; y=H-55
    if col>1: break
    c.setFont('Helvetica-Bold' if heading else 'Helvetica',8.5 if heading else 8); c.setFillColor(colors.HexColor('#102A43') if heading else colors.HexColor('#172B4D')); c.drawString(x0+col*(colw+gap),y,line); y-=10 if heading else 9
   y-=3
  if page in (3,5,6):
   f={3:'architecture.png',5:'category_comparison.png',6:'attack_success_comparison.png'}[page]; p=root/'publication/figures'/f
   if p.exists(): c.drawImage(str(p),x0,H-295,width=colw,height=115, preserveAspectRatio=True,anchor='n')
  c.showPage()
 c.save()

def set_columns(section, count=2):
 sectPr=section._sectPr; cols=sectPr.xpath('./w:cols')
 if not cols: cols=OxmlElement('w:cols'); sectPr.append(cols)
 cols[0].set(qn('w:num'),str(count)); cols[0].set(qn('w:space'),'360')

def build_docx(root:Path,out:Path):
 d=Document(); set_columns(d.sections[0]); texts=paper_text(); chunks=[texts[:4],texts[4:7],texts[7:10],texts[10:13],texts[13:16],texts[16:19],texts[19:22],texts[22:]]
 for page,chunk in enumerate(chunks):
  if page: d.add_page_break()
  for i,b in enumerate(chunk):
   p=d.add_paragraph(); p.paragraph_format.space_after=Pt(4)
   r=p.add_run(b); r.bold=(b.isupper() or b.startswith(('I.','II.','III.','IV.','V.','VI.','VII.','VIII.','REFERENCES')) or (page==0 and i==0)); r.font.size=Pt(15 if page==0 and i==0 else 8.5)
  if page in (2,4,5):
   f={2:'architecture.png',4:'category_comparison.png',5:'attack_success_comparison.png'}[page]; p=d.add_paragraph(); p.add_run().add_picture(str(root/'publication/figures'/f),width=Inches(3.2))
 d.save(out)

def build_paper(root:Path,pdf:Path,docx:Path): pdf.parent.mkdir(parents=True,exist_ok=True); build_pdf(root,pdf); build_docx(root,docx)
if __name__=='__main__':
 import argparse; ap=argparse.ArgumentParser(); ap.add_argument('--root',default='.'); ap.add_argument('--pdf',default='artifacts/argus_ieee_research_paper.pdf'); ap.add_argument('--docx',default='artifacts/argus_ieee_research_paper.docx'); a=ap.parse_args(); build_paper(Path(a.root),Path(a.pdf),Path(a.docx))
