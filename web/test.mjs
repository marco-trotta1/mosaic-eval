import assert from "node:assert/strict"
import {mkdir} from "node:fs/promises"

await mkdir("../scratch", {recursive:true})
import {chromium} from "playwright"

const browser = await chromium.launch()
try {
  for (const width of [1340, 375]) {
    const page = await browser.newPage({viewport:{width, height:950}})
    const errors = []
    page.on("pageerror", error => errors.push(error.message))
    await page.goto(process.argv[2] || "http://127.0.0.1:8743/")
    await page.locator("#percent").waitFor({timeout:10000})
    await page.getByRole("radiogroup",{name:"Odd seats"}).getByRole("radio",{name:"GPT-6.3"}).waitFor()
    assert.match(await page.locator("#reply").textContent(), /GPT-6.3 Astra/)
    const score = label => page.locator(".compare").filter({hasText: label}).locator("strong").textContent()
    assert.equal(await score("GPT-6.3"), "77.8%")
    assert.equal(await score("Fable 5.2"), "100.0%")
    assert.equal(await score("Gemma 12B"), "87.5%")
    assert.match(await page.locator("#treatment").textContent(), /budgets differ/)
    await page.getByRole("radio",{name:"JSON"}).click()
    assert.equal(await page.getByRole("radio",{name:"Fable 5.2"}).count(),0)
    assert.equal(await page.locator(".compare").count(),3)
    await page.getByRole("radio",{name:"One letter"}).click()
    assert.ok(await page.locator(".compare").count() >= 5)
    for (const [name, label] of [["Odd seats","GPT-6.3"],["Even seats","Fable 5.2"]]) {
      await page.getByRole("radiogroup",{name}).getByRole("radio",{name:label}).click()
    }
    const colors = await page.evaluate(() => {
      function light(color) {
        const [r,g,b] = color.match(/\d+/g).slice(0,3).map(Number).map(x => x / 255)
          .map(x => x <= .04045 ? x / 12.92 : ((x+.055)/1.055)**2.4)
        return r*.2126 + g*.7152 + b*.0722
      }
      function ratio(a,b) { return (Math.max(a,b)+.05)/(Math.min(a,b)+.05) }
      return [...document.querySelectorAll("button[data-role], [aria-checked=true], .intro p")].map(el=>{
        const style = getComputedStyle(el)
        const bg = style.backgroundColor.startsWith("rgba") ? getComputedStyle(document.documentElement).backgroundColor : style.backgroundColor
        return ratio(light(bg),light(style.color))
      })
    })
    assert.ok(Math.min(...colors) >= 4.5)
    const initial = await page.locator("#percent").textContent()
    assert.equal(await page.locator("ui-segmented-control-item[aria-checked=true]").count(), 7)
    assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth))
    const labels = await page.evaluate(async () => {
      const {agent} = await import("./app.js")
      return agent.snapshot().map(item => item.label)
    })
    assert.equal(labels.length, 16)
    assert.equal(new Set(labels.filter(Boolean)).size, 16)
    const group = page.getByRole("radio",{name:"8",exact:true}).first()
    await group.focus()
    await page.keyboard.press("ArrowLeft")
    assert.match(await page.locator("#prompt").textContent(), /group of 4/)
    await page.keyboard.press("ArrowRight")
    assert.match(await page.locator("#prompt").textContent(), /group of 8/)
    const changed = await page.evaluate(async () => {
      const {agent} = await import("./app.js")
      return agent.act({steps:[
        {ref:"Group size",action:"setValue",args:["2"]},
        {ref:"Skill reports",action:"setValue",args:["Flip all"]},
        {ref:"Prompt frame",action:"setValue",args:["Example"]},
        {ref:"Inspect worker",action:"setValue",args:["2"]},
        {ref:"Switch seat 1 from A to B",action:"press"}
      ]})
    })
    assert.ok(changed.ok, JSON.stringify(changed))
    assert.equal(await page.locator("#skill0").textContent(),"B")
    assert.match(await page.locator("#sharing").textContent(),/group of 2/)
    assert.match(await page.locator("#prompt").textContent(), /group of 2 includes 2 A specialists/)
    assert.match(await page.locator("#prompt").textContent(), /harmonic mean/)
    assert.match(await page.locator("#reply").textContent(), /Seat 2/)
    await page.getByRole("button",{name:"Reset roster"}).click()
    assert.equal(await page.locator("#skill0").textContent(),"A")
    for (const name of ["Odd seats", "Even seats"]) {
      await page.getByRole("radiogroup",{name}).getByRole("radio",{name:"Llama 3B"}).click()
    }
    assert.equal(await page.locator("#percent").textContent(),await page.locator(".compare").filter({hasText:"Llama 3B"}).locator("strong").textContent())
    assert.match(await page.locator("#prompt").textContent(), /Reply with only one letter/)
    assert.match(await page.locator("#treatment").textContent(), /Exploratory/)
    await page.getByRole("radio",{name:"JSON"}).click()
    assert.doesNotMatch(await page.locator("#prompt").textContent(), /Reply with only one letter/)
    await page.reload()
    await page.locator("#percent").waitFor()
    assert.equal(await page.locator("#percent").textContent(), initial)
    assert.deepEqual(errors, [])
    await page.screenshot({path:`../scratch/page-${width}.png`,fullPage:true})
    console.log(width, "px, 16 named controls, keyboard, agent, reset, model comparison OK")
    await page.close()
  }
} finally {
  await browser.close()
}
