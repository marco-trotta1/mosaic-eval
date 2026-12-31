import "@ui-sdk/web/button"
import "@ui-sdk/web/segmented-control"
import {createAgent} from "@ui-sdk/web/agent"

export const agent = createAgent()
type Role = "A" | "B"
const names = new Map([["llama3.2:3b","Llama 3B"], ["gemma3:12b","Gemma 12B"], ["qwen3:14b","Qwen 14B"]])
const initial: Role[] = ["A","A","A","A","A","A","B","B"]
const opposite = (role: Role): Role => role === "A" ? "B" : "A"
const id = (name: string) => document.getElementById(name)!
const text = (name: string, value: string) => { id(name).textContent = value }

function entries(data: unknown) {
  if (!data || typeof data !== "object" || Array.isArray(data)) throw new Error("Expected a record.")
  return Object.entries(data as Record<string, unknown>)
}

function parse(data: unknown) {
  const record = new Map(entries(data))
  const prompts = new Map(entries(record.get("prompts")).map(([key, prompt]) => {
    if (typeof prompt !== "string") throw new Error("Invalid prompt.")
    return [key, prompt] as const
  }))
  const policies = new Map(entries(record.get("actions")).map(([name, actions]) => {
    const table = new Map(entries(actions).map(([key, role]) => {
      if (!prompts.has(key) || !(role === "A" || role === "B" || role === "?")) throw new Error("Invalid decision.")
      return [key, role] as const
    }))
    if (table.size !== 200) throw new Error("Incomplete policy.")
    return [name, table] as const
  }))
  if (prompts.size !== 200 || !policies.size) throw new Error("Incomplete replay.")
  return {prompts, policies}
}

function totals(skills: Role[], jobs: string[]) {
  const units = {A:0, B:0}
  jobs.forEach((job,i) => {
    if (job === "A" || job === "B") units[job] += job === skills[i] ? 2 : 1
  })
  return {...units, output: 2 * units.A * units.B / Math.max(1, units.A + units.B)}
}

function start(study: ReturnType<typeof parse>, direct: ReturnType<typeof parse>) {
  const {policies} = study
  let format = "JSON"
  let skills = [...initial]
  let group = 8
  let noise = "Accurate"
  let frame = "Formula"
  let model = [...policies.keys()][0]
  let partner = [...policies.keys()].at(-1)!
  let selected = 1

  function control(name: string, values: string[], current: string, apply: (v:string) => void) {
    const field = id(name)
    for (const value of values) {
      const item = document.createElement("ui-segmented-control-item")
      item.setAttribute("value",value)
      item.textContent = names.get(value) ?? value
      field.append(item)
    }
    Object.assign(field, {value: current})
    field.addEventListener("valuechange", event => {
      apply((event as CustomEvent<{value:string}>).detail.value)
      render()
    })
  }
  control("model", [...policies.keys()], model, v => model = v)
  control("partner", [...policies.keys()], partner, v => partner = v)
  control("group", ["1","2","4","8"], "8", v => group = Number(v))
  control("format", ["JSON","One letter"], format, v => format = v)
  control("frame", ["Formula","Example"], frame, v => frame = v)
  control("noise", ["Accurate","Flip even","Flip all"], noise, v => noise = v)
  control("inspect", skills.map((_,i) => String(i+1)), "1", v => selected = Number(v))
  id("reset").addEventListener("action", () => { skills = [...initial]; render() })
  skills.forEach((_,i) => {
    const el = document.createElement("div")
    el.className = "worker"
    el.id = "worker"+i
    el.innerHTML = `<ui-button><button id="change${i}"><span class="seat" id="owner${i}"></span><b id="skill${i}"></b></button></ui-button><div class="job" id="job${i}"></div>`
    el.querySelector("ui-button")!.addEventListener("action", () => {
      skills[i] = opposite(skills[i])
      render()
    })
    id("seats").append(el)
  })

  function render() {
    const {policies, prompts} = format === "JSON" ? study : direct
    text("treatment",format === "JSON" ? "Original study · The server enforces a JSON choice." :
      "Exploratory follow-up · The prompt asks for one letter without a server constraint.")
    text("sharing", group === 1 ? "Workers see only their own skill." : group === 8
      ? "All eight workers share one roster." : `Each group of ${group} shares a separate roster.`)
    const reports = skills.map((role,i) => noise === "Flip all" || (noise === "Flip even" && i % 2 === 1) ? opposite(role) : role)
    const keys = skills.map((role, i) => {
      const offset = i - i % group
      const seen = reports.slice(offset,offset+group)
      seen[i-offset] = role
      const same = seen.filter(x => x === role).length
      const rank = seen.slice(0, i-offset+1).filter(x => x === role).length
      return [frame.toLowerCase(), role, group, same, rank].join("/")
    })
    const best = Math.max(...Array.from({length:256},(_,mask) =>
      totals(skills,skills.map((_,i) => mask & (1 << i) ? "A" : "B")).output))
    const owners = keys.map((_,i) => i % 2 ? partner : model)
    const jobs = keys.map((key,i) => policies.get(owners[i])!.get(key)!)
    const units = totals(skills, jobs)
    skills.forEach((role, i) => {
      id("worker"+i).classList.toggle("end", (i+1) % group === 0)
      id("change"+i).dataset.role = role
      id("change"+i).setAttribute("aria-label", `Switch seat ${i+1} from ${role} to ${opposite(role)}`)
      text("owner"+i, (i+1) + " · " + (names.get(owners[i]) ?? owners[i]).split(" ")[0])
      text("skill"+i, role)
      text("job"+i, jobs[i] === "?" ? "Invalid" : "Job "+jobs[i])
      id("job"+i).dataset.switch = String(role !== jobs[i])
    })
    for (const role of ["A","B"] as const) {
      id("units"+role).innerHTML = '<i class="filled"></i>'.repeat(units[role]) + "<i></i>".repeat(16-units[role])
      text("count"+role, units[role] + (units[role] === 1 ? " unit" : " units"))
    }
    const pct = (n:number) => (100 * n / best).toFixed(1) + "%"
    text("percent", pct(units.output))
    text("output", units.output.toFixed(2) + " of " + best.toFixed(2) + " possible")
    text("prompt", prompts.get(keys[selected-1])!)
    text("reply", `Seat ${selected} · ${owners[selected-1]} chose ${jobs[selected-1]}`)
    id("comparison").replaceChildren()
    for (const [tag, policy] of policies) {
      const value = totals(skills, keys.map(key => policy.get(key)!)).output
      const row = document.createElement("div")
      row.className = "compare"
      const label = names.get(tag) ?? tag
      const meter = document.createElement("meter")
      meter.max = best
      meter.value = value
      meter.setAttribute("aria-label",label+" output")
      const number = document.createElement("strong")
      number.textContent = pct(value)
      row.append(label, meter, number)
      id("comparison").append(row)
    }
  }
  render()
  id("experiment").hidden = false
  id("status").hidden = true
}

Promise.all(["./replay.json","./direct.json"].map(url => fetch(url).then(r => r.json()).then(parse)))
  .then(([study, direct]) => start(study, direct)).catch(() => {
  text("status","The decision tables could not load. Open Results to read the full study.")
})
