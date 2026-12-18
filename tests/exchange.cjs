const assert = require('node:assert/strict')
const html = require('node:fs').readFileSync('QuantForge.html', 'utf8')
// Run the simulator up to the DOM event bindings.
const engine = html.split('<script>')[1].split('</script>')[0].split('names.forEach')[0]
require('node:vm').runInNewContext(engine + `
  draw = () => {}
  start()
  assert.equal(t, 540)
  while (t < 2340) {
    tick()
    assert(bids[0].p < asks[0].p)
  }
  assert.equal(t, 2340)

  // A partial fill at the same price should consume the older order first.
  asks = []
  bids = []
  order(-1, 20, 100)
  order(-1, 30, 100)
  order(1, 25, Infinity, accounts[4])
  assert.equal(asks[0].q, 25)
  assert.equal(accounts[4].cash, 9974.875)
`, { assert })
console.log('Exchange checks passed')
