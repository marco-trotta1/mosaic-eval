# Replay interface

The static page opens the [one-letter comparison](../docs/frontier.json). It also keeps the [original JSON study](../docs/replay.json).
The [Factory study](../docs/factory.md) defines how the page computes a worker's private view.
The browser computes the optimum locally by checking all 256 assignments.
The default example has two A specialists and six B specialists.
We chose it after collection to illustrate excess switching. The report averages all 256 rosters.
The report control can flip the specialties of even-numbered seats or every seat.
Each worker sees its own true specialty. This page shows one roster and one report pattern at a time.

Use Node.js 22 and npm. Run these commands from the repository root.

```sh
npm ci --prefix web
npm --prefix web run build
python3 -m http.server 8743 --bind 127.0.0.1 --directory docs
```

Open [the preview](http://127.0.0.1:8743). Use a second terminal to run the browser tests.

```sh
cd web
npx playwright install chromium
npm test
```

Pass a deployed URL with a trailing slash to test a published copy.

```sh
npm test -- https://marco-trotta1.github.io/mosaic-eval/
```

The build checks TypeScript and bundles the UI SDK with the page.
The UI SDK packages use the [Apache License 2.0](../docs/ui-sdk-LICENSE.txt).

The answer format control switches between the original [JSON decisions](../docs/replay.json) and the [hosted and local decisions](../docs/frontier.json).
The original study only has local models. The format control updates the eligible models for both seat groups.
Use the prompt inspector to see the wording and the recorded choice.
The first format requires a JSON string. The second adds a one-letter instruction and removes that requirement.
