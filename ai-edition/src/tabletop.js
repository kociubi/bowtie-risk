/* AI edition adapter for the tabletop planner (tabletop.html). Uses the page's own globals: X, allItems,
   aiExercisePrompt, aiApplyExercise (the same prompt and checks as the offline "Draft an exercise with AI"). */
const PAGE = (() => ({
  draftKey:'tabletop.ai-draft',
  ask:'Describe the exercise, or the change you want',
  placeholder:'For example: Half-day exercise for metering, IT security and the call center. A cellular carrier outage stops AMI collectors reporting for a whole region during a heat wave.',
  emptyMsg:'Describe the exercise or the change first.',
  buttonTitle:'Describe an exercise and Claude drafts or changes the plan',
  iconLeft:'#3b6cf6', iconRight:'#e0a100',
  examples:[
    {short:'From the linked bowtie', mode:'new', text:'Plan a full-day exercise on the linked bowtie\'s threat path: three modules (detection, containment, recovery and return to operations), a decision point per module using the linked trees, and a branch where containment fails.'},
    {short:'Business continuity', mode:'new', text:'Half-day business continuity exercise: the primary data center loses power and cooling for 30 hours. Executives and IT decide when to fail over, what to tell customers, and how to come back.'},
    {short:'Add a time branch', mode:'extend', text:'Add a branch when the customer reconnect target passes, with an escalation track, and a discussion question about it.'}
  ],
  modes:() => [{id:'new', label:'New plan from my description (keeps the linked bowtie and trees)'}, {id:'extend', label:'Change the exercise open now'}],
  defaultMode:() => allItems().length ? 1 : 0,
  prompt(mode, text){ return {prompt:aiExercisePrompt(text, mode === 'extend')}; },
  apply(mode, raw){ try { aiApplyExercise(raw, mode === 'extend' ? 'change' : 'new'); return true; } catch (e) { return false; } },
  doneMsg:mode => mode === 'new' ? 'Claude drafted the exercise. Undo (Ctrl+Z) to go back.' : 'Claude updated the exercise. Undo (Ctrl+Z) to go back.',
  help:`<h4>What it does</h4>
<ul><li>This is the AI edition of the Tabletop Planner, running inside Claude. <b>Ask Claude</b> (the ✦ button in the toolbar, or the first item in the <b>File</b> menu, in Edit mode) drafts a whole exercise plan from a description (objectives, roles, recovery targets, modules of injects, decision points, branches and return-to-operations gates) or changes the exercise open now.</li>
<li>Claude works from the linked bowtie's threat path and barrier play states, and names the linked decision trees and their actions. Recovery target values it suggests are placeholders: check them against your business impact analysis.</li>
<li>The answer is checked the same way as opening an exercise file, then applied in one step. <b>Undo</b> (Ctrl+Z) brings back what you had.</li></ul>
<h4>Your data</h4>
<ul><li>When you press <b>Build with Claude</b>, your description, the linked bowtie's threat path and the linked trees' actions (and, for a change, the current plan) are sent to Claude on your own account. Nothing is sent before you press it.</li>
<li>Exercises are kept in this browser, as in the offline version. Use <b>Save</b> to keep a JSON copy: exports and saves ask you to confirm the download.</li></ul>
<h4>Differences from the offline version</h4>
<ul><li>Open and Save use an upload and a download, not a linked file, so auto-save to a file is off.</li>
<li>The offline version (tabletop.html in the repository) has no network access; its <b>Draft an exercise with AI</b> works by copy and paste instead.</li></ul>`
}))();
