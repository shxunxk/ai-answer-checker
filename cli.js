import {createElement as h} from 'react';
import {Box, Text, render} from 'ink';
import {createInterface} from 'node:readline/promises';
import {spawnSync} from 'node:child_process';
import {fileURLToPath} from 'node:url';
import {stripVTControlCharacters as clean} from 'node:util';

const usage = 'Usage: node cli.js [--demo | "policy" "answer" | --files policy.txt answer.txt]';
const colors = {supported: 'green', contradicted: 'red', unsupported: 'yellow', ambiguous: 'magenta'};

function Report({rows}) {
  const count = rows.filter(row => row.verdict === 'supported').length;
  return h(Box, {flexDirection: 'column'},
    h(Text, {bold: true, color: 'cyan'}, 'ANSWER CHECK   /   ' + count + ' of ' + rows.length + ' supported'),
    rows.map(({claim, verdict, evidence}, i) =>
      h(Box, {key: i, flexDirection: 'column', marginTop: 1},
        h(Text, null, h(Text, {bold: true, color: colors[verdict]}, verdict.toUpperCase()), '  ', clean(claim)),
        evidence.length
          ? evidence.map((line, j) => h(Text, {dimColor: true, key: j}, '  Policy: ' + clean(line)))
          : h(Text, {dimColor: true}, '  No matching policy statement')
      )
    )
  );
}

async function inputs(args) {
  if (!args.length) {
    if (!process.stdin.isTTY) throw Error(usage);
    const rl = createInterface({input: process.stdin, output: process.stdout});
    try {
      console.log('ANSWER CHECK   /   Enter one line per prompt');
      return [await rl.question('1  Policy     > '), await rl.question('2  AI answer  > ')];
    } finally {
      rl.close();
    }
  }
  if (args.length === 1 && args[0] === '--demo')
    return ['Shipping is free. You cannot return gift cards.',
            'Shipping is free. You can return gift cards. Delivery takes one day.'];
  if (args.length === 3 && args[0] === '--files') return args;
  if (args.length === 2 && args[0] !== '--files') return args;
  throw Error(usage);
}

async function main(args) {
  if (['-h', '--help'].includes(args[0])) return console.log(usage);
  const values = await inputs(args);
  if (values.some(value => !value.trim())) throw Error('Please provide both inputs.');
  const checker = fileURLToPath(new URL('./checker.py', import.meta.url));
  const flags = values.length === 3 ? ['--files'] : [];
  const result = spawnSync(process.env.PYTHON || 'python',
    [checker, ...flags, '--', ...values.slice(-2)], {encoding: 'utf8'});
  if (result.error) throw result.error;
  if (result.status) throw Error(clean(result.stderr.trim()));
  const rows = JSON.parse(result.stdout);
  if (!rows.length) throw Error('No claims found in the answer.');
  const view = render(h(Report, {rows}), {patchConsole: false});
  view.unmount();
}

main(process.argv.slice(2)).catch(error => {
  console.error(error.message);
  process.exitCode = 1;
});
